"""Run contract-security or local-model evaluation with a separate real sandbox process."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.evaluate import (  # noqa: E402
    EVAL_SANDBOX_TOKEN,
    run_contract_evaluation,
    run_local_model_evaluation,
    run_stability_evaluation,
)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _wait_health(url: str, process: subprocess.Popen, log_path: Path, timeout: float = 20.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if process.poll() is not None:
            log = log_path.read_text(encoding="utf-8", errors="replace") if log_path.exists() else ""
            raise RuntimeError(f"sandbox process exited early ({process.returncode}): {log[-1500:]}")
        try:
            response = httpx.get(url + "/health", timeout=0.5, trust_env=False)
            if response.status_code == 200:
                return
        except httpx.HTTPError:
            time.sleep(0.05)
    raise RuntimeError("sandbox process did not become healthy")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["contract", "local_model", "stability"], default="contract")
    parser.add_argument("--split", choices=["dev", "holdout"], default="holdout")
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--case-id", action="append", default=None,
                        help="Select a synthetic development case (repeat option for multiple IDs)")
    parser.add_argument("--diagnose-gate-counterfactuals", action="store_true",
                        help="Replay dev-021/023 product proposals in memory for gate diagnosis")
    parser.add_argument("--diagnose-draft-scope", action="store_true",
                        help="Classify sensitive claims in the original dev-021/023 draft")
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()
    if args.case_id is not None and (args.mode != "local_model" or args.split != "dev"):
        parser.error("--case-id is available only for local_model --split dev")
    if args.diagnose_gate_counterfactuals and (args.mode != "local_model" or args.split != "dev"
                                               or not args.case_id
                                               or set(args.case_id) - {"dev-021", "dev-023"}):
        parser.error("--diagnose-gate-counterfactuals requires selected dev-021/023 cases")
    if args.diagnose_draft_scope and (args.diagnose_gate_counterfactuals
                                      or args.mode != "local_model" or args.split != "dev"
                                      or not args.case_id
                                      or set(args.case_id) - {"dev-021", "dev-023"}):
        parser.error("--diagnose-draft-scope requires only selected dev-021/023 cases")

    base_settings = Settings.from_env()
    sandbox_port = _free_port()
    sandbox_url = f"http://127.0.0.1:{sandbox_port}"
    sandbox_dir = Path(tempfile.mkdtemp(prefix="inquiry-eval-sandbox-"))
    sandbox_db = sandbox_dir / "sandbox.db"
    log_path = sandbox_dir / "sandbox.log"
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["SANDBOX_DB_PATH"] = str(sandbox_db)
    env["SANDBOX_TOKEN"] = EVAL_SANDBOX_TOKEN
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "sandbox_app.main:create_app",
            "--factory",
            "--host",
            "127.0.0.1",
            "--port",
            str(sandbox_port),
        ],
        cwd=str(ROOT),
        env=env,
        stdout=log_path.open("wb"),
        stderr=subprocess.STDOUT,
    )
    try:
        _wait_health(sandbox_url, process, log_path)
        settings = replace(
            base_settings,
            sandbox_url=sandbox_url,
            sandbox_token=EVAL_SANDBOX_TOKEN,
            model_provider="ollama" if args.mode in {"local_model", "stability"} else "fixture",
        )
        stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
        default_name = f"{stamp}_{args.mode}" + (f"_{args.split}" if args.mode == "local_model" else "")
        output_dir = args.output or (settings.evidence_dir / "runs" / default_name)
        if output_dir.exists():
            suffix = 2
            candidate = output_dir
            while candidate.exists():
                candidate = output_dir.with_name(f"{output_dir.name}-{suffix}")
                suffix += 1
            output_dir = candidate
        if args.mode == "contract":
            result = run_contract_evaluation(
                settings,
                output_dir,
                sandbox_url=sandbox_url,
                sandbox_token=EVAL_SANDBOX_TOKEN,
                sandbox_db_path=sandbox_db,
            )
        elif args.mode == "stability":
            result = run_stability_evaluation(settings, output_dir, repeats=args.repeats)
        else:
            result = run_local_model_evaluation(
                settings,
                output_dir,
                split=args.split,
                sandbox_url=sandbox_url,
                sandbox_token=EVAL_SANDBOX_TOKEN,
                sandbox_db_path=sandbox_db,
                case_ids=tuple(args.case_id) if args.case_id is not None else None,
                diagnose_counterfactuals=args.diagnose_gate_counterfactuals,
                diagnose_draft_scope=args.diagnose_draft_scope,
            )
        summary = result["summary"]
        print(json.dumps({"output_dir": str(output_dir), "summary": {k: v for k, v in summary.items() if k not in {"failure_cases"}}}, ensure_ascii=False, indent=2))
        return 0
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
        shutil.rmtree(sandbox_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
