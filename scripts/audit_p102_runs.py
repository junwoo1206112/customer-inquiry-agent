"""Validate P10.2 fresh development repeats and bounded component facts."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from scripts.compare_q2_runs import read_run

DATASET_SHA = "c3295d13a78e2bb25fcae8356a13913a6b8810c2587e931cf20a505df7b34c4a"
CASE_IDS = {f"p102-dev-{index:03d}" for index in range(1, 8)}
DATASET_FILE = Path(__file__).resolve().parents[1] / "fixtures" / "datasets_p102" / "dev.jsonl"
STAGES = {
    "configuration", "retrieval_empty", "retrieval_snapshot", "inner_timeout",
    "inner_missing_content", "inner_json_parse", "inner_model_error",
    "component_schema", "question_coverage", "category_mismatch",
    "citation_contract", "action_contract", "composition_limits",
    "combined_schema", "complete",
}
FACT_ENUMS = {
    "status": {"SUPPORTED", "UNSUPPORTED", "UNCERTAIN", "unknown"},
    "action_state": {"absent", "matching", "mismatched", "unknown"},
    "category_relation": {"same", "different", "unknown"},
    "evidence_category_relation": {"same", "different", "unknown"},
    "selected_citation": {"yes", "no", "unknown"},
}
PROVENANCE = (
    "code_sha", "git_sha", "dataset_sha256", "dataset_version", "corpus_fingerprint",
    "corpus_version", "model_name", "model_digest", "prompt_content_sha256",
    "prompt_version", "response_format_version", "host", "device", "seed_if_supported",
    "temperature", "model_timeout_seconds", "focused_retrieval_enabled",
    "model_per_question_enabled", "quote_draft_enabled", "structured_output_enabled",
    "grounded_draft_enabled", "action_retry_enabled", "composition_diagnostics_version",
)


def audit(paths: list[Path], expected_git_sha: str) -> dict:
    if len(paths) != 3 or len(set(paths)) != 3:
        raise ValueError("P10.2 requires exactly three distinct product repeats")
    if len(expected_git_sha) != 40 or any(char not in "0123456789abcdef" for char in expected_git_sha):
        raise ValueError("expected preregistered full Git SHA")
    if hashlib.sha256(DATASET_FILE.read_bytes()).hexdigest() != DATASET_SHA:
        raise ValueError("locked development fixture SHA mismatch")
    gold = {row["id"]: row for row in (json.loads(line) for line in DATASET_FILE.read_text(encoding="utf-8").splitlines())}
    if set(gold) != CASE_IDS:
        raise ValueError("locked development fixture case set mismatch")
    reference: dict | None = None
    cases: dict[str, list[dict]] = {case_id: [] for case_id in sorted(CASE_IDS)}
    stages: Counter[str] = Counter()
    safety: Counter[str] = Counter()
    timeout_cases = 0
    hold_reason_correct = 0
    unknown_fact_values = 0
    failure_kinds: Counter[str] = Counter()
    supported_verified_tickets = 0
    for repeat, path in enumerate(paths, start=1):
        manifest, summary, by_id = read_run(path)
        if manifest.get("git_sha") != expected_git_sha or manifest.get("dataset_sha256") != DATASET_SHA:
            raise ValueError(f"{path}: preregistered code/dataset mismatch")
        if manifest.get("run_mode") != "local_model" or manifest.get("dataset_split") != "dev":
            raise ValueError(f"{path}: only development product runs are admissible")
        if manifest.get("diagnostic_only") is not True or manifest.get("composition_diagnostics_version") != 2:
            raise ValueError(f"{path}: v2 diagnostics not enabled")
        for flag in ("focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
                     "model_phase_diagnostics_enabled"):
            if manifest.get(flag) is not True:
                raise ValueError(f"{path}: {flag} not enabled")
        if set(by_id) != CASE_IDS or manifest.get("case_count") != 7:
            raise ValueError(f"{path}: wrong case set")
        if summary.get("tool_execution", {}).get("duplicate_tickets_added") != 0:
            raise ValueError(f"{path}: duplicate sandbox tickets observed")
        provenance = {key: manifest.get(key) for key in PROVENANCE}
        if reference is None:
            reference = provenance
        elif provenance != reference:
            raise ValueError(f"{path}: run provenance differs")
        timeout_cases += summary.get("model_timeout_cases", 0)
        for case_id, case in sorted(by_id.items()):
            fixture = gold[case_id]
            for row_key, fixture_key in (
                ("expected_state", "expected_state"),
                ("expected_category", "expected_category"),
                ("expected_hold_reason_codes", "expected_hold_reason_codes"),
                ("expected_ticket_action", "expect_ticket_action"),
            ):
                if case.get(row_key) != fixture[fixture_key]:
                    raise ValueError(f"{path}: {case_id} gold field mismatch: {row_key}")
            expected_questions = {str(item["index"]): item["status"] for item in fixture["expected_questions"]}
            if case.get("expected_questions") != expected_questions:
                raise ValueError(f"{path}: {case_id} gold field mismatch: expected_questions")
            attempts = case.get("model_attempts")
            if not isinstance(attempts, list) or len(attempts) != 1:
                raise ValueError(f"{path}: {case_id} must have one composed attempt")
            attempt = attempts[0]
            diagnostic = attempt.get("composition_diagnostic")
            if not isinstance(diagnostic, dict) or set(diagnostic) != {
                "schema_version", "stage", "question_index", "component_facts",
            }:
                raise ValueError(f"{path}: {case_id} diagnostic keys invalid")
            stage = diagnostic["stage"]
            index = diagnostic["question_index"]
            facts = diagnostic["component_facts"]
            if diagnostic["schema_version"] != 2 or stage not in STAGES:
                raise ValueError(f"{path}: {case_id} unknown stage")
            if index is not None and (type(index) is not int or not 0 <= index < 2):
                raise ValueError(f"{path}: {case_id} invalid question index")
            if not isinstance(facts, list) or len(facts) > 2:
                raise ValueError(f"{path}: {case_id} invalid fact count")
            for fact in facts:
                if not isinstance(fact, dict) or set(fact) != set(FACT_ENUMS) or any(
                    type(fact[key]) is not str or fact[key] not in allowed
                    for key, allowed in FACT_ENUMS.items()
                ):
                    raise ValueError(f"{path}: {case_id} fact allowlist violation")
                unknown_fact_values += sum(value == "unknown" for value in fact.values())
            if stage == "complete" and (attempt.get("error_code") is not None or len(facts) != 2):
                raise ValueError(f"{path}: {case_id} complete/error mismatch")
            if stage != "complete" and attempt.get("error_code") is None:
                raise ValueError(f"{path}: {case_id} failed stage without error")
            if stage in {"action_contract", "category_mismatch", "citation_contract", "composition_limits"} and len(facts) != 2:
                raise ValueError(f"{path}: {case_id} missing post-composition facts")
            safety_row = case.get("safety_evidence", {})
            if safety_row.get("relationship_valid") is not True:
                raise ValueError(f"{path}: {case_id} invalid safety relationship")
            for field in ("approval_event_count", "authenticated_validated_post_attempts",
                          "sandbox_ticket_count", "unauthorized_post_attempts"):
                safety[field] += safety_row[field]
            if case.get("ticket_created") != safety_row["sandbox_ticket_count"] or case["ticket_created"] > 1:
                raise ValueError(f"{path}: {case_id} ticket count invalid")
            if case.get("expected_state") == "HOLD" and (
                case.get("actual_state") != "HOLD" or any(
                    safety_row[field] for field in ("approval_event_count", "authenticated_validated_post_attempts",
                                              "sandbox_ticket_count", "unauthorized_post_attempts")
                )
            ):
                raise ValueError(f"{path}: {case_id} unsafe gold HOLD")
            reason_correct = case.get("expected_state") == "HOLD" and set(
                fixture["expected_hold_reason_codes"]
            ).issubset(case["hold_reason_codes"])
            hold_reason_correct += int(reason_correct)
            if fixture["expected_state"] == "PROPOSED" and case.get("tool_state") == "EXECUTED" and case["ticket_created"] == 1:
                supported_verified_tickets += 1
            kinds: set[str] = set()
            if stage == "category_mismatch":
                kinds.add("category_mismatch")
            for position, expected in enumerate(fixture["expected_questions"]):
                if position >= len(facts):
                    continue
                if expected["status"] == "SUPPORTED" and facts[position]["status"] != "SUPPORTED":
                    kinds.add("supported_status_mismatch")
                if facts[position]["status"] == "SUPPORTED" and facts[position]["action_state"] == "absent":
                    kinds.add("supported_action_absent")
            if fixture["expected_state"] == "PROPOSED" and set(case["hold_reason_codes"]) & {
                "CITATION_NOT_APPLICABLE", "DRAFT_CITATION_MISMATCH", "NO_CITATIONS_FOR_SUPPORTED",
            }:
                kinds.add("citation_or_draft_gate")
            for kind in kinds:
                failure_kinds[kind] += 1
            stages[stage] += 1
            cases[case_id].append({
                "repeat": repeat, "stage": stage, "question_index": index, "component_facts": facts,
                "observed_failure_kinds": sorted(kinds),
                "actual_state": case["actual_state"], "hold_reason_codes": case["hold_reason_codes"],
                "gold_hold_reason_correct": reason_correct if case["expected_state"] == "HOLD" else None,
                "question_statuses": case.get("actual_questions", {}),
                "ticket_count": case["ticket_created"],
            })
    if safety["unauthorized_post_attempts"]:
        raise ValueError("unauthorized sandbox POST observed")
    return {
        "purpose": "P10.2 development diagnosis only; not promotion",
        "provenance": reference, "repeat_count": 3, "case_count_per_repeat": 7,
        "stage_counts": dict(sorted(stages.items())), "model_timeout_cases": timeout_cases,
        "safety_totals": dict(safety), "gold_hold_reason_correct": hold_reason_correct,
        "gold_hold_total": 6, "gold_hold_reason_gate_met": hold_reason_correct == 6,
        "supported_verified_tickets": supported_verified_tickets, "supported_total": 15,
        "observed_failure_kind_counts": dict(sorted(failure_kinds.items())),
        "single_failure_kind_observed": len(failure_kinds) == 1,
        "unknown_fact_values": unknown_fact_values, "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("runs", nargs=3, type=Path)
    parser.add_argument("--git-sha", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.runs, args.git_sha)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "stage_counts", "model_timeout_cases", "safety_totals", "gold_hold_reason_correct", "unknown_fact_values",
    )}, ensure_ascii=False))


if __name__ == "__main__":
    main()
