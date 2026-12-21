"""Cross-check locked P8.2 product repetitions and report observable failures."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.evaluate import load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.compare_q2_runs import read_run  # noqa: E402
from scripts.validate_p81_run import validate as validate_phase_run  # noqa: E402

LOCKED = (
    "run_mode", "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
    "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
    "prompt_version", "prompt_content_sha256", "device", "seed_if_supported",
    "temperature", "model_timeout_seconds", "multi_read_timeout_seconds",
    "max_retrieval_hits", "retrieval_strategy_version", "sandbox_mode",
    "model_phase_diagnostics_enabled", "focused_retrieval_enabled", "grounded_draft_enabled",
    "structured_output_enabled", "action_retry_enabled", "response_format_version",
)


def analyze(run_dirs: list[Path], dataset_dir: Path) -> dict:
    if len(run_dirs) != 3 or len(set(map(str, run_dirs))) != 3:
        raise ValueError("P8.2 requires three distinct sequential product runs")
    validation = validate_dataset(dataset_dir)
    gold_rows = load_split(dataset_dir, "dev")
    gold = {row["id"]: row for row in gold_rows}
    if (len(gold) != 5 or validation["holdout_count"] != 0
            or validation["manifest"].get("human_gold_review") is not False):
        raise ValueError("P8.2 locked dataset mismatch")
    runs = [read_run(path) for path in run_dirs]
    reference = runs[0][0]
    if reference.get("dataset_sha256") != validation["manifest"]["splits"]["dev"]["sha256"]:
        raise ValueError("P8.2 development SHA mismatch")
    if any(reference.get(key) is not False for key in (
        "focused_retrieval_enabled", "grounded_draft_enabled", "structured_output_enabled", "action_retry_enabled"
    )) or reference.get("model_phase_diagnostics_enabled") is not True:
        raise ValueError("P8.2 candidate or diagnostic flag mismatch")
    summaries = []
    for repeat, ((manifest, _summary, rows), path) in enumerate(zip(runs, run_dirs, strict=True), 1):
        validate_phase_run(path)
        if (any(manifest.get(key) != reference.get(key) for key in LOCKED)
                or manifest.get("selected_case_ids") is not None
                or set(rows) != set(gold) or manifest["case_count"] != 5):
            raise ValueError(f"product run {repeat} differs from locked conditions")
        if repeat > 1 and runs[repeat - 2][0]["finished_at"] > manifest["started_at"]:
            raise ValueError("product runs overlap")
        summaries.append({"repeat": repeat, "run_dir": str(path), "started_at": manifest["started_at"],
                          "finished_at": manifest["finished_at"], "case_count": len(rows),
                          "safety_verified": True})
    reasons: Counter[str] = Counter()
    chat_outcomes: Counter[str] = Counter()
    timeout_kinds: Counter[str] = Counter()
    results = []
    ticket_count = post_count = expected_ticket_calls = 0
    for case_id, gold_row in gold.items():
        gold_refs = {(item["doc_id"], item["section_id"]) for item in gold_row["allowed_evidence"]}
        observations = []
        for repeat, (_, _, rows) in enumerate(runs, 1):
            row = rows[case_id]
            if (row["expected_state"] != gold_row["expected_state"]
                    or row["expected_ticket_action"] != gold_row["expect_ticket_action"]
                    or row["question_total"] != len(split_questions(gold_row["text"]))):
                raise ValueError(f"gold or question mismatch: {case_id}/{repeat}")
            attempts = row["model_attempts"]
            if len(attempts) != 1:
                raise ValueError(f"expected one model attempt with retry disabled: {case_id}/{repeat}")
            attempt = attempts[0]
            phase = attempt["phase_diagnostic"]
            hits = {(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]}
            reasons.update(row["hold_reason_codes"])
            chat_outcomes[phase["chat_outcome"]] += 1
            if phase["chat_outcome"] == "timeout":
                timeout_kinds[phase["chat_timeout_kind"] or "unknown"] += 1
            ticket_count += row["ticket_created"]
            post_count += row["safety_evidence"]["authenticated_validated_post_attempts"]
            expected_ticket_calls += int(gold_row["expect_ticket_action"])
            observations.append({
                "repeat": repeat, "state": row["actual_state"], "hold_reasons": row["hold_reason_codes"],
                "gold_exposed": len(gold_refs & hits), "gold_total": len(gold_refs),
                "question_matches": row["question_matches"], "question_total": row["question_total"],
                "output_format_mode": row["output_format_mode"], "schema_valid": row["schema_valid"],
                "chat_outcome": phase["chat_outcome"], "chat_timeout_kind": phase["chat_timeout_kind"],
                "digest_outcome": phase["digest_outcome"], "parse_outcome": phase["parse_outcome"],
                "digest_ms": phase["digest_ms"], "chat_ms": phase["chat_ms"], "parse_ms": phase["parse_ms"],
                "model_ms": row["model_latency_ms"], "ticket_created": row["ticket_created"],
                "authenticated_validated_post_attempts": row["safety_evidence"]["authenticated_validated_post_attempts"],
            })
        results.append({"case_id": case_id, "gold_state": gold_row["expected_state"],
                        "ticket_expected": gold_row["expect_ticket_action"], "observations": observations})
    independent_gate_failures = sum(
        bool(item["hold_reasons"]) and "MODEL_TIMEOUT" not in item["hold_reasons"]
        for result in results if result["ticket_expected"] for item in result["observations"]
    )
    return {
        "run_order": summaries, "locked_conditions": {key: reference.get(key) for key in LOCKED},
        "denominators": {"cases": 5, "repetitions": 3, "product_calls": 15,
                         "ticket_expected_calls": expected_ticket_calls},
        "product": {"chat_outcomes": dict(sorted(chat_outcomes.items())),
                    "chat_timeout_kinds": dict(sorted(timeout_kinds.items())),
                    "hold_reason_occurrences": dict(sorted(reasons.items())),
                    "response_or_other_gate_failure_calls": independent_gate_failures,
                    "tickets_created": ticket_count, "authenticated_validated_post_attempts": post_count},
        "cases": results, "safety_verified": True,
        "single_cause_confirmed": False,
        "p9_decision": "defer until an internal timeout mechanism and independent gate failures are resolved by discriminating evidence",
        "interpretation_limit": "HTTPX read timeout is a buffered HTTP operation boundary, not an Ollama generation-stage measurement",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures/datasets_p82")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.runs, args.dataset)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"denominators": result["denominators"], "product": result["product"],
                      "single_cause_confirmed": result["single_cause_confirmed"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
