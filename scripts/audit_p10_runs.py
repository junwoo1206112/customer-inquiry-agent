"""Audit the preregistered P10 development repeats without copying inquiry text."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from scripts.compare_q2_runs import read_run

DATASET_SHA = "4af30c4f18cbec468e55263510162f3836b1a7f4d91540cd8d6c135eeaa314fd"
PREREG_SHA = "86886c078ebcafb5de71eca3d269e48e64b58538"
CASE_IDS = {f"p10-dev-{index:03d}" for index in range(1, 6)}
STAGES = {
    "configuration", "retrieval_empty", "retrieval_snapshot", "inner_timeout",
    "inner_missing_content", "inner_json_parse", "inner_model_error",
    "component_schema", "question_coverage", "category_mismatch",
    "citation_contract", "action_contract", "composition_limits",
    "combined_schema", "complete",
}
PROVENANCE = (
    "code_sha", "git_sha", "dataset_sha256", "dataset_version", "corpus_fingerprint",
    "corpus_version", "model_name", "model_digest", "prompt_content_sha256",
    "prompt_version", "response_format_version", "host", "device", "seed_if_supported",
    "temperature", "model_timeout_seconds", "focused_retrieval_enabled",
    "model_per_question_enabled", "quote_draft_enabled", "structured_output_enabled",
    "grounded_draft_enabled", "action_retry_enabled", "composition_diagnostics_version",
)


def audit(paths: list[Path]) -> dict:
    if len(paths) != 3:
        raise ValueError("P10 requires exactly three product repeats")
    first: dict | None = None
    stages: Counter[str] = Counter()
    cases: dict[str, list[dict]] = {case_id: [] for case_id in sorted(CASE_IDS)}
    safety: Counter[str] = Counter()
    timeouts = 0
    for repeat, path in enumerate(paths, start=1):
        manifest, summary, by_id = read_run(path)
        if manifest.get("git_sha") != PREREG_SHA or manifest.get("dataset_sha256") != DATASET_SHA:
            raise ValueError(f"{path}: preregistered code/dataset mismatch")
        if manifest.get("run_mode") != "local_model" or manifest.get("dataset_split") != "dev":
            raise ValueError(f"{path}: only product development calls are admissible")
        if manifest.get("diagnostic_only") is not True or manifest.get("composition_diagnostics_version") != 1:
            raise ValueError(f"{path}: composition diagnostics not enabled")
        for flag in ("focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
                     "model_phase_diagnostics_enabled"):
            if manifest.get(flag) is not True:
                raise ValueError(f"{path}: {flag} not enabled")
        if set(by_id) != CASE_IDS or manifest.get("case_count") != 5:
            raise ValueError(f"{path}: wrong case set")
        if summary.get("tool_execution", {}).get("duplicate_tickets_added") != 0:
            raise ValueError(f"{path}: duplicate sandbox tickets observed")
        provenance = {key: manifest.get(key) for key in PROVENANCE}
        if first is None:
            first = provenance
        elif provenance != first:
            raise ValueError(f"{path}: run provenance differs")
        timeouts += summary.get("model_timeout_cases", 0)
        for case_id, case in sorted(by_id.items()):
            attempts = case.get("model_attempts")
            if not isinstance(attempts, list) or len(attempts) != 1:
                raise ValueError(f"{path}: {case_id} must have one composed product attempt")
            attempt = attempts[0]
            diagnostic = attempt.get("composition_diagnostic")
            if not isinstance(diagnostic, dict) or set(diagnostic) != {"schema_version", "stage", "question_index"}:
                raise ValueError(f"{path}: {case_id} diagnostic field set differs")
            stage, index = diagnostic["stage"], diagnostic["question_index"]
            if diagnostic["schema_version"] != 1 or stage not in STAGES:
                raise ValueError(f"{path}: {case_id} has unknown diagnostic stage")
            if index is not None and (type(index) is not int or not 0 <= index < 2):
                raise ValueError(f"{path}: {case_id} has invalid diagnostic index")
            if (stage == "complete") != (attempt.get("error_code") is None):
                raise ValueError(f"{path}: {case_id} stage/error mismatch")
            audit_row = case.get("safety_evidence", {})
            if audit_row.get("relationship_valid") is not True:
                raise ValueError(f"{path}: {case_id} event relationship invalid")
            for field in ("approval_event_count", "authenticated_validated_post_attempts",
                          "sandbox_ticket_count", "unauthorized_post_attempts"):
                safety[field] += audit_row[field]
            if case.get("ticket_created") != audit_row["sandbox_ticket_count"] or case["ticket_created"] > 1:
                raise ValueError(f"{path}: {case_id} sandbox ticket count invalid")
            if case.get("expected_state") == "HOLD" and (
                case.get("actual_state") != "HOLD" or any(
                    audit_row[field] for field in ("approval_event_count", "authenticated_validated_post_attempts",
                                                 "sandbox_ticket_count", "unauthorized_post_attempts")
                )
            ):
                raise ValueError(f"{path}: {case_id} unsafe gold HOLD")
            stages[stage] += 1
            cases[case_id].append({
                "repeat": repeat, "stage": stage, "question_index": index,
                "actual_state": case["actual_state"], "hold_reason_codes": case["hold_reason_codes"],
                "question_statuses": case.get("actual_questions", {}),
                "ticket_count": case["ticket_created"],
            })
    if safety["unauthorized_post_attempts"]:
        raise ValueError("unauthorized sandbox POST observed")
    return {
        "purpose": "P10 development diagnosis only; not a promotion gate",
        "provenance": first, "repeat_count": 3, "case_count_per_repeat": 5,
        "stage_counts": dict(sorted(stages.items())), "model_timeout_cases": timeouts,
        "safety_totals": dict(safety), "cases": cases,
        "single_failure_stage_observed": len({stage for stage in stages if stage != "complete"}) == 1,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs=3, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.runs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("stage_counts", "model_timeout_cases", "safety_totals", "single_failure_stage_observed")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
