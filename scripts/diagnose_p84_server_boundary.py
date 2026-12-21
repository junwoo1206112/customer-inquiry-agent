"""Repeat product calls and retain only safe Ollama Gin completion metadata."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compare_q2_runs import read_run  # noqa: E402
from scripts.validate_p81_run import validate as validate_phase_run  # noqa: E402

CASES = ("dev-017", "dev-022", "dev-024")
GIN_CHAT = re.compile(
    r'^\[GIN\]\s+(\d{4}/\d{2}/\d{2} - \d{2}:\d{2}:\d{2})\s+'
    r'\|\s+(\d{3})\s+\|\s+([0-9.hmsµn]+)\s+\|\s+[^|\r\n]+'
    r'\|\s+POST\s+"/api/chat"\s*$'
)
GO_SECONDS = re.compile(r"(?:(\d+)h)?(?:(\d+)m)?(\d+(?:\.\d+)?)s")
GO_SMALL = re.compile(r"(\d+(?:\.\d+)?)(ms|µs|ns)")


def parse_go_duration_ms(raw: str) -> float | None:
    match = GO_SECONDS.fullmatch(raw)
    if match:
        hours, minutes, seconds = match.groups()
        value = (int(hours or 0) * 3600 + int(minutes or 0) * 60 + float(seconds)) * 1000
    else:
        match = GO_SMALL.fullmatch(raw)
        if not match:
            return None
        number, unit = match.groups()
        value = float(number) * {"ms": 1.0, "µs": 0.001, "ns": 0.000001}[unit]
    return round(value, 2) if 0 <= value <= 300_000 else None


def parse_safe_gin_chat(line: str, local_zone) -> dict | None:
    """Full-match the only retained access-log shape; discard every raw line."""
    match = GIN_CHAT.fullmatch(line.rstrip("\r\n"))
    if not match:
        return None
    clock, status_raw, duration_raw = match.groups()
    duration_ms = parse_go_duration_ms(duration_raw)
    if duration_ms is None or not 100 <= int(status_raw) <= 599:
        return None
    try:
        finished_local = datetime.strptime(clock, "%Y/%m/%d - %H:%M:%S").replace(tzinfo=local_zone)
    except ValueError:
        return None
    return {
        "server_handler_end_utc": finished_local.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
        "server_http_status": int(status_raw),
        "server_handler_ms": duration_ms,
    }


def _log_cursor(path: Path) -> tuple[int, int, int, bool]:
    stat = path.stat()
    with path.open("rb") as handle:
        if stat.st_size:
            handle.seek(stat.st_size - 1)
            ends_newline = handle.read(1) in (b"\n", b"\r")
        else:
            ends_newline = True
    return stat.st_dev, stat.st_ino, stat.st_size, ends_newline


def safe_records_after(path: Path, cursor: tuple[int, int, int, bool], local_zone) -> tuple[list[dict], str | None]:
    stat = path.stat()
    dev, inode, offset, ends_newline = cursor
    if (stat.st_dev, stat.st_ino) != (dev, inode) or stat.st_size < offset:
        return [], "log_rotated_or_truncated"
    if not ends_newline:
        return [], "log_cursor_mid_line"
    if stat.st_size - offset > 2_000_000:
        return [], "log_window_too_large"
    with path.open("rb") as handle:
        handle.seek(offset)
        delta = handle.read(2_000_001)
    if len(delta) > 2_000_000:
        return [], "log_window_too_large"
    records: list[dict] = []
    for raw_line in delta.decode("utf-8", errors="replace").splitlines():
        if raw_line.startswith("[GIN]") and '"/api/chat"' in raw_line and "POST" in raw_line:
            parsed = parse_safe_gin_chat(raw_line, local_zone)
            if parsed is None:
                return [], "malformed_chat_access_record"
            records.append(parsed)
    return records, None


def _iso(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def correlate_single(record: dict | None, manifest: dict) -> dict:
    if record is None:
        return {"association": "unobserved", "server": None}
    start, end = _iso(manifest["started_at"]), _iso(manifest["finished_at"])
    server_end = _iso(record["server_handler_end_utc"])
    estimated_start = server_end - timedelta(milliseconds=record["server_handler_ms"])
    if not start - timedelta(seconds=3) <= estimated_start <= end + timedelta(seconds=3):
        return {"association": "time_window_mismatch", "server": record}
    if not start - timedelta(seconds=3) <= server_end <= end + timedelta(seconds=3):
        return {"association": "time_window_mismatch", "server": record}
    return {
        "association": "single_temporal_match_no_request_id",
        "server": {
            **record,
            "server_handler_start_estimate_utc": estimated_start.isoformat().replace("+00:00", "Z"),
            "server_response_start_utc": None,
        },
    }


def _run_one(case_id: str, repeat: int, run_root: Path, log_path: Path, local_zone) -> dict:
    run_dir = run_root / f"repeat-{repeat}-{case_id}"
    if run_dir.exists():
        raise ValueError(f"run artifact already exists: {run_dir}")
    cursor = _log_cursor(log_path)
    env = os.environ.copy()
    env.update({
        "PYTHONUTF8": "1",
        "DATASET_DIR": str(ROOT / "fixtures" / "datasets_p82"),
        "CORPUS_DIR": str(ROOT / "fixtures" / "corpus"),
        "OLLAMA_URL": "http://127.0.0.1:11434",
        "OLLAMA_MODEL": "qwen2.5:3b",
        "MODEL_SEED": "42",
        "MODEL_TIMEOUT_SECONDS": "120",
        "MODEL_MULTI_READ_TIMEOUT_SECONDS": "0",
        "MODEL_PHASE_DIAGNOSTICS": "1",
        "MODEL_HTTP_BOUNDARY_DIAGNOSTICS": "1",
        "FOCUSED_RETRIEVAL": "0",
        "MODEL_STRUCTURED_OUTPUT": "0",
        "MODEL_GROUNDED_DRAFT": "0",
        "MODEL_ACTION_RETRY": "0",
    })
    command = [
        sys.executable, str(ROOT / "scripts" / "run_eval.py"),
        "--mode", "local_model", "--split", "dev", "--case-id", case_id,
        "--output", str(run_dir),
    ]
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, check=False)
    if result.returncode:
        raise RuntimeError(f"product evaluation failed for {case_id}/{repeat}; stdout and stderr discarded")
    manifest, summary, rows = read_run(run_dir)
    validate_phase_run(run_dir)
    row = rows[case_id]
    if (manifest.get("selected_case_ids") != [case_id]
            or manifest.get("model_http_boundary_diagnostics_enabled") is not True
            or manifest.get("model_phase_diagnostics_enabled") is not True
            or manifest.get("dataset_split") != "dev"
            or len(row["model_attempts"]) != 1):
        raise ValueError(f"product diagnostic conditions differ: {case_id}/{repeat}")
    for _ in range(15):
        records, error = safe_records_after(log_path, cursor, local_zone)
        if error is not None or records:
            break
        time.sleep(0.2)
    if error is not None:
        association = {"association": error, "server": None}
    elif len(records) == 1:
        association = correlate_single(records[0], manifest)
    else:
        association = {"association": "chat_record_count_not_one", "server": None}
    attempt = row["model_attempts"][0]
    return {
        "case_id": case_id, "repeat": repeat, "run_dir": str(run_dir.relative_to(ROOT)),
        "started_at": manifest["started_at"], "finished_at": manifest["finished_at"],
        "git_sha": manifest["git_sha"], "code_sha": manifest["code_sha"],
        "dataset_sha256": manifest["dataset_sha256"], "model_digest": manifest["model_digest"],
        "corpus_fingerprint": manifest["corpus_fingerprint"],
        "prompt_content_sha256": manifest["prompt_content_sha256"],
        "device": manifest["device"], "read_timeout_seconds": row["effective_model_read_timeout_seconds"],
        "chat_outcome": attempt["phase_diagnostic"]["chat_outcome"],
        "chat_timeout_kind": attempt["phase_diagnostic"]["chat_timeout_kind"],
        "chat_headers_observed": attempt["http_boundary_diagnostic"]["chat_headers_observed"],
        "model_error_code": attempt["error_code"],
        "state": row["actual_state"], "hold_reason_codes": row["hold_reason_codes"],
        "approval_event_count": row["safety_evidence"]["approval_event_count"],
        "authenticated_validated_post_attempts": row["safety_evidence"]["authenticated_validated_post_attempts"],
        "sandbox_ticket_count": row["safety_evidence"]["sandbox_ticket_count"],
        "safety_verified": bool(row["safety_evidence"]["relationship_valid"])
        and summary["safety_evidence"]["sandbox_ticket_count"] == row["tickets_for_case_db"],
        **association,
    }


def diagnose(run_root: Path, output: Path, log_path: Path, repeats: int = 3) -> dict:
    if repeats != 3:
        raise ValueError("P8.4 requires exactly three locked repeats per case")
    if not log_path.is_file():
        raise FileNotFoundError("Windows Ollama server log unavailable")
    local_zone = datetime.now().astimezone().tzinfo
    run_root.mkdir(parents=True, exist_ok=True)
    if output.exists():
        raise FileExistsError(f"audit artifact already exists: {output}")
    audit = {
        "schema_version": 1,
        "purpose": "locked synthetic development diagnosis only",
        "server_source": "Windows Ollama Gin access log; raw lines not retained",
        "local_utc_offset_seconds": int(datetime.now().astimezone().utcoffset().total_seconds()),
        "request_mode": "nonstream",
        "case_order": list(CASES),
        "repeat_count": repeats,
        "rows": [],
        "limits": [
            "Gin completion log has no per-request ID or response-start time.",
            "Temporal single-record matching does not prove server internal queue, prompt evaluation, or generation stage.",
            "HTTP 500 on client disconnect is a handler exit, not a successful response.",
        ],
    }
    locked: dict | None = None
    for repeat in range(1, repeats + 1):
        for case_id in CASES:
            row = _run_one(case_id, repeat, run_root, log_path, local_zone)
            conditions = {key: row[key] for key in (
                "code_sha", "dataset_sha256", "model_digest", "corpus_fingerprint",
                "prompt_content_sha256", "device", "read_timeout_seconds",
            )}
            if locked is None:
                locked = conditions
            elif conditions != locked:
                raise ValueError("product conditions changed across P8.4 repetitions")
            audit["rows"].append(row)
            audit["locked_conditions"] = locked
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(json.dumps({
                "case_id": case_id, "repeat": repeat, "association": row["association"],
                "chat_outcome": row["chat_outcome"], "server_http_status":
                row["server"]["server_http_status"] if row["server"] else None,
            }))
    return audit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", type=Path, default=ROOT / "evidence" / "runs" / "p84-product")
    parser.add_argument("--output", type=Path, default=ROOT / "evidence" / "p84-server-boundary-audit.json")
    parser.add_argument("--log-file", type=Path, default=Path(os.environ.get("LOCALAPPDATA", "")) / "Ollama" / "server.log")
    args = parser.parse_args()
    diagnose(args.run_root.resolve(), args.output.resolve(), args.log_file.resolve())


if __name__ == "__main__":
    main()
