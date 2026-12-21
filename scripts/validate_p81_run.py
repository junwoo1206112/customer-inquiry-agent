"""Validate opt-in P8.1 phase metadata against a local-model run and safety audit."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.providers import ModelPhaseDiagnostic  # noqa: E402
from scripts.compare_q2_runs import _safety_verified, read_run  # noqa: E402

KEYS = set(ModelPhaseDiagnostic(
    last_boundary="complete", digest_outcome="verified", digest_timeout_kind=None,
    digest_ms=0, chat_outcome="response", chat_timeout_kind=None, chat_ms=0,
    parse_outcome="ok", parse_ms=0, read_timeout_seconds=120,
).to_record())
ENUMS = {
    "last_boundary": {"target_validation", "digest_lookup", "chat_request", "chat_response", "response_parse", "complete"},
    "digest_outcome": {"not_started", "verified", "not_installed", "unverified", "timeout", "transport_error", "invalid_response"},
    "chat_outcome": {"not_started", "response", "timeout", "transport_error", "redirect", "response_too_large", "http_status"},
    "parse_outcome": {"not_started", "ok", "http_json_invalid", "missing_content", "model_json_invalid"},
}
TIMEOUT_KINDS = {None, "connect", "write", "read", "pool", "other"}


def validate(run_dir: Path) -> dict:
    manifest, summary, rows = read_run(run_dir)
    if (manifest.get("run_mode") != "local_model" or manifest.get("dataset_split") != "dev"
            or manifest.get("model_phase_diagnostics_enabled") is not True
            or not manifest.get("model_digest") or not manifest.get("code_sha")
            or not _safety_verified(summary, rows)):
        raise ValueError("diagnostic run manifest or safety evidence invalid")
    outcomes: Counter[str] = Counter()
    timeout_kinds: Counter[str] = Counter()
    case_records = []
    for case_id, row in rows.items():
        attempts = row.get("model_attempts", [])
        if not attempts:
            raise ValueError(f"missing model attempt: {case_id}")
        for attempt in attempts:
            diagnostic = attempt.get("phase_diagnostic")
            if not isinstance(diagnostic, dict) or set(diagnostic) != KEYS:
                raise ValueError(f"diagnostic field allowlist mismatch: {case_id}")
            if diagnostic["schema_version"] != 1 or diagnostic["request_mode"] != "nonstream":
                raise ValueError(f"diagnostic schema mismatch: {case_id}")
            for key, allowed in ENUMS.items():
                if diagnostic[key] not in allowed:
                    raise ValueError(f"diagnostic enum mismatch: {case_id}/{key}")
            for key in ("digest_timeout_kind", "chat_timeout_kind"):
                if diagnostic[key] not in TIMEOUT_KINDS:
                    raise ValueError(f"diagnostic timeout kind mismatch: {case_id}/{key}")
            for key in ("digest_ms", "chat_ms", "parse_ms", "read_timeout_seconds"):
                value = diagnostic[key]
                if value is not None and (type(value) not in (int, float)
                                          or not math.isfinite(value) or value < 0 or value > 1e9):
                    raise ValueError(f"diagnostic number invalid: {case_id}/{key}")
            if diagnostic["chat_outcome"] == "timeout":
                if attempt.get("error_code") != "MODEL_TIMEOUT" or diagnostic["parse_outcome"] != "not_started":
                    raise ValueError(f"timeout and model error disagree: {case_id}")
                timeout_kinds[diagnostic["chat_timeout_kind"] or "unknown"] += 1
            if diagnostic["last_boundary"] == "complete" and diagnostic["parse_outcome"] != "ok":
                raise ValueError(f"completed attempt has no parsed response: {case_id}")
            outcomes[diagnostic["chat_outcome"]] += 1
        case_records.append({"case_id": case_id, "state": row["actual_state"],
                             "hold_reason_codes": row["hold_reason_codes"],
                             "attempt_count": len(attempts), "ticket_created": row["ticket_created"]})
    return {"run_dir": str(run_dir), "git_sha": manifest["git_sha"], "code_sha": manifest["code_sha"],
            "model_digest": manifest["model_digest"], "dataset_sha256": manifest["dataset_sha256"],
            "case_count": len(rows), "model_attempt_count": sum(row["attempt_count"] for row in case_records),
            "chat_outcomes": dict(sorted(outcomes.items())), "chat_timeout_kinds": dict(sorted(timeout_kinds.items())),
            "safety_verified": True, "authenticated_validated_post_attempts": summary["safety_evidence"]["authenticated_validated_post_attempts"],
            "tickets_created": summary["tool_execution"]["tickets_created"], "cases": case_records,
            "interpretation_limit": "HTTPX timeout kind identifies an operation, not an internal Ollama generation stage"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.run_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("case_count", "model_attempt_count", "chat_outcomes", "chat_timeout_kinds", "safety_verified")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
