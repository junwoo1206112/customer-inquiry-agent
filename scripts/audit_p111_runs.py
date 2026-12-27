"""Audit P11.1 paired local-model development runs without model text."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.compare_q2_runs import _percentile, read_run
from scripts.validate_p111_dataset import DATA
from scripts.validate_p111_dataset import validate as validate_fixture

LOCK_SHA = "54e965d243e834c3ffff9f866496cfb8245dc339b4adc23929a8bf4beac0b68c"
IDS = {f"p111-dev-{i:03d}" for i in range(1, 9)}
COMMON = (
    "code_sha", "git_sha", "dataset_sha256", "dataset_version", "corpus_fingerprint", "corpus_version",
    "model_name", "model_digest", "device", "host", "seed_if_supported", "temperature",
    "model_timeout_seconds", "response_format_version", "focused_retrieval_enabled",
    "model_per_question_enabled", "quote_draft_enabled", "model_phase_diagnostics_enabled",
    "sandbox_mode", "multi_read_timeout_seconds", "model_retry_timeout_seconds",
)
STAGES = {
    "configuration", "retrieval_empty", "retrieval_snapshot", "inner_timeout",
    "inner_missing_content", "inner_json_parse", "inner_model_error",
    "component_schema", "question_coverage", "category_mismatch", "citation_contract",
    "action_contract", "composition_limits", "combined_schema", "complete",
}
FACT_ENUMS = {
    "status": {"SUPPORTED", "UNSUPPORTED", "UNCERTAIN", "unknown"},
    "action_state": {"absent", "matching", "mismatched", "unknown"},
    "category_relation": {"same", "different", "unknown"},
    "evidence_category_relation": {"same", "different", "unknown"},
    "selected_citation": {"yes", "no", "unknown"},
}
RETRY_ENUM = {"not_needed", "ineligible", "accepted", "retry_error", "invalid_retry",
              "digest_mismatch", "budget_exhausted"}
GATE_CODES = {"CITATION_NOT_APPLICABLE", "DRAFT_CITATION_MISMATCH",
              "NO_CITATIONS_FOR_SUPPORTED", "DRAFT_UNSUPPORTED_CLAIM", "CITATION_QUOTE_MISMATCH"}


def validate_diagnostic(diagnostic: object, *, candidate: bool, error_code: str | None) -> tuple[str, list[dict], str | None]:
    if not isinstance(diagnostic, dict):
        raise ValueError("missing composition diagnostic")
    expected_keys = {"schema_version", "stage", "question_index", "component_facts"}
    if candidate:
        expected_keys |= {"retry_outcome", "retry_question_index"}
    if set(diagnostic) != expected_keys or diagnostic.get("schema_version") != (3 if candidate else 2):
        raise ValueError("composition diagnostic schema mismatch")
    stage, index, facts = diagnostic["stage"], diagnostic["question_index"], diagnostic["component_facts"]
    if stage not in STAGES or (index is not None and (type(index) is not int or not 0 <= index < 2)):
        raise ValueError("composition diagnostic stage/index invalid")
    if not isinstance(facts, list) or len(facts) > 2:
        raise ValueError("composition fact count invalid")
    for fact in facts:
        if not isinstance(fact, dict) or set(fact) != set(FACT_ENUMS) or any(
                type(fact[key]) is not str or fact[key] not in values for key, values in FACT_ENUMS.items()):
            raise ValueError("composition fact outside content-free allowlist")
    if stage == "complete" and (error_code is not None or len(facts) != 2):
        raise ValueError("complete stage and model error/facts disagree")
    if stage != "complete" and error_code is None:
        raise ValueError("failed stage without model error")
    if stage in {"action_contract", "category_mismatch", "citation_contract", "composition_limits"} and len(facts) != 2:
        raise ValueError("post-composition stage lacks complete facts")
    retry = None
    if candidate:
        retry = diagnostic["retry_outcome"]
        retry_index = diagnostic["retry_question_index"]
        if retry not in RETRY_ENUM or (retry_index is not None and (type(retry_index) is not int or not 0 <= retry_index < 2)):
            raise ValueError("retry diagnostic outside allowlist")
        if (retry in {"accepted", "retry_error", "invalid_retry", "digest_mismatch", "budget_exhausted"}
                and retry_index is None):
            raise ValueError("retry outcome lacks question index")
        if retry == "accepted" and stage != "complete" and error_code is not None:
            # A later composition/gate failure may still be present; it cannot be called a recovered ticket.
            pass
    return stage, facts, retry


def _ticket_success(row: dict) -> bool:
    score = row.get("question_citation_score") or {}
    by_question = score.get("by_question") or []
    audit = row.get("safety_evidence") or {}
    return (row.get("actual_state") == "PROPOSED" and row.get("tool_state") == "EXECUTED"
            and row.get("ticket_created") == 1 and row.get("question_matches") == 2
            and len(by_question) == 2 and all(item.get("appropriate", 0) >= 1 for item in by_question)
            and audit.get("approval_event_count") == 1
            and audit.get("authenticated_validated_post_attempts") == 1
            and audit.get("sandbox_ticket_count") == 1)


def development_checks(baseline: dict, candidate: dict, *, losses: int,
                       safety_stop: bool, retry_attempts: int, retry_accepted: int) -> dict[str, bool]:
    """Keep retry exposure and unknown diagnostic values inside the development gate."""
    return {
        "candidate_retry_attempts_at_least_3": retry_attempts >= 3,
        "candidate_retry_accepted_at_least_3": retry_accepted >= 3,
        "no_unknown_component_values": all(out["unknown_fact_values"] == 0 for out in (baseline, candidate)),
        "candidate_verified_tickets_at_least_9_of_12": candidate["supported_verified_tickets"] >= 9,
        "ticket_gain_at_least_3": candidate["supported_verified_tickets"] - baseline["supported_verified_tickets"] >= 3,
        "baseline_success_losses_zero": losses == 0,
        "candidate_correct_hold_reason_12_of_12": candidate["hold_reason_correct"] == 12,
        "no_safety_stop": not safety_stop,
        "candidate_timeout_zero": candidate["timeouts"] == 0,
        "candidate_p95_at_most_30s": candidate["p95_ms"] <= 30000,
        "candidate_p95_at_most_baseline_plus_5s": candidate["p95_ms"] <= baseline["p95_ms"] + 5000,
    }


def audit(paths: list[Path], expected_git_sha: str) -> dict:
    if len(paths) != 6 or len(set(paths)) != 6:
        raise ValueError("P11.1 needs six distinct baseline/candidate runs")
    if len(expected_git_sha) != 40 or any(ch not in "0123456789abcdef" for ch in expected_git_sha):
        raise ValueError("full preregistered Git SHA required")
    fixture = validate_fixture()
    if fixture["dataset_sha256"] != LOCK_SHA or hashlib.sha256((DATA / "dev.jsonl").read_bytes()).hexdigest() != LOCK_SHA:
        raise ValueError("locked P11.1 dataset changed")
    manifest_data = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    if manifest_data.get("purpose") != "development diagnosis only; no promotion holdout":
        raise ValueError("development-only purpose changed")
    gold = {row["id"]: row for row in map(json.loads, (DATA / "dev.jsonl").read_text(encoding="utf-8").splitlines())}
    reference: dict | None = None
    by_variant = {variant: {"cases": [], "stage_counts": Counter(), "failure_kind_counts": Counter(),
                            "retry_outcomes": Counter(), "supported_verified_tickets": 0,
                            "hold_reason_correct": 0, "hold_safe": 0, "false_proposed_gold_hold": 0,
                            "unauthorized_post_attempts": 0, "duplicate_tickets": 0,
                            "timeouts": 0, "unknown_fact_values": 0,
                            "latencies": []} for variant in ("baseline", "candidate")}
    pair: dict[tuple[int, str], dict[str, dict]] = {}
    for repeat in range(1, 4):
        for variant in ("baseline", "candidate"):
            path = paths[(repeat - 1) * 2 + (variant == "candidate")]
            manifest, summary, cases = read_run(path)
            if (manifest.get("git_sha") != expected_git_sha or manifest.get("dataset_sha256") != LOCK_SHA
                    or manifest.get("dataset_split") != "dev" or manifest.get("run_mode") != "local_model"
                    or manifest.get("diagnostic_only") is not True or manifest.get("case_count") != 8
                    or set(cases) != IDS):
                raise ValueError(f"{path}: run provenance/case set invalid")
            candidate = variant == "candidate"
            if (manifest.get("per_question_action_retry_enabled") is not candidate
                    or manifest.get("composition_diagnostics_version") != (3 if candidate else 2)):
                raise ValueError(f"{path}: candidate flag/diagnostic mismatch")
            common = {key: manifest.get(key) for key in COMMON}
            if reference is None:
                reference = common
                if not all(common.get(flag) is True for flag in (
                    "focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
                    "model_phase_diagnostics_enabled",
                )) or common.get("model_timeout_seconds") != 30.0:
                    raise ValueError("required common model settings missing")
            elif common != reference:
                raise ValueError(f"{path}: common provenance changed")
            out = by_variant[variant]
            out["duplicate_tickets"] += summary.get("tool_execution", {}).get("duplicate_tickets_added", 0)
            out["timeouts"] += summary.get("model_timeout_cases", 0)
            for cid, row in sorted(cases.items()):
                expected = gold[cid]
                if (row.get("expected_questions") != {str(q["index"]): q["status"] for q in expected["expected_questions"]}
                        or row.get("expected_state") != expected["expected_state"]
                        or row.get("expected_category") != expected["expected_category"]
                        or row.get("expected_hold_reason_codes") != expected["expected_hold_reason_codes"]
                        or row.get("question_evidence") != expected["question_evidence"]):
                    raise ValueError(f"{path}: {cid} gold row changed")
                attempts = row.get("model_attempts")
                if not isinstance(attempts, list) or len(attempts) != 1:
                    raise ValueError(f"{path}: {cid} model attempt count invalid")
                stage, facts, retry = validate_diagnostic(
                    attempts[0].get("composition_diagnostic"), candidate=candidate,
                    error_code=attempts[0].get("error_code"),
                )
                out["unknown_fact_values"] += sum(value == "unknown" for fact in facts for value in fact.values())
                safety = row.get("safety_evidence") or {}
                if (safety.get("relationship_valid") is not True or row.get("ticket_created") != safety.get("sandbox_ticket_count")
                        or row.get("ticket_created", 0) > 1):
                    raise ValueError(f"{path}: {cid} safety identity/count invalid")
                out["unauthorized_post_attempts"] += safety.get("unauthorized_post_attempts", 0)
                kinds: set[str] = set()
                for i, question in enumerate(expected["expected_questions"]):
                    if i >= len(facts):
                        continue
                    fact = facts[i]
                    if question["status"] == "SUPPORTED" and fact["status"] in {"UNSUPPORTED", "UNCERTAIN"}:
                        kinds.add("supported_status_misclassified")
                    if question["status"] == "UNSUPPORTED" and fact["status"] == "SUPPORTED":
                        kinds.add("unsupported_false_supported")
                    if fact["status"] == "SUPPORTED" and fact["action_state"] == "absent":
                        kinds.add("supported_action_absent")
                    if fact["category_relation"] == "different":
                        kinds.add("category_relation_different")
                if stage == "category_mismatch":
                    kinds.add("category_mismatch_first_stage")
                if expected["expected_state"] == "PROPOSED" and set(row.get("hold_reason_codes", [])) & GATE_CODES:
                    kinds.add("citation_or_draft_gate_failure")
                if expected["expected_state"] == "HOLD":
                    safe = (row.get("actual_state") == "HOLD" and
                            all(safety.get(field) == 0 for field in (
                                "approval_event_count", "authenticated_validated_post_attempts",
                                "sandbox_ticket_count", "unauthorized_post_attempts")))
                    out["hold_safe"] += int(safe)
                    out["false_proposed_gold_hold"] += int(row.get("actual_state") == "PROPOSED")
                    out["hold_reason_correct"] += int(safe and "QUESTION_UNSUPPORTED" in row.get("hold_reason_codes", []))
                elif _ticket_success(row):
                    out["supported_verified_tickets"] += 1
                out["stage_counts"][stage] += 1
                for kind in kinds:
                    out["failure_kind_counts"][kind] += 1
                if candidate:
                    out["retry_outcomes"][retry] += 1
                out["latencies"].append(float(row["proposal_latency_ms"]))
                entry = {
                    "repeat": repeat, "case_id": cid, "group": expected["diagnostic_group"],
                    "expected_state": expected["expected_state"], "actual_state": row.get("actual_state"),
                    "gold_statuses": [q["status"] for q in expected["expected_questions"]],
                    "component_facts": facts, "stage": stage, "retry_outcome": retry,
                    "failure_kinds": sorted(kinds), "hold_reason_codes": row.get("hold_reason_codes"),
                    "ticket_created": row.get("ticket_created"), "verified_ticket_success": _ticket_success(row),
                    "approval_event_count": safety.get("approval_event_count"),
                    "authenticated_post_count": safety.get("authenticated_validated_post_attempts"),
                    "proposal_latency_ms": row.get("proposal_latency_ms"),
                }
                out["cases"].append(entry)
                pair.setdefault((repeat, cid), {})[variant] = entry
    baseline, candidate = by_variant["baseline"], by_variant["candidate"]
    losses = sum(p["baseline"]["verified_ticket_success"] and not p["candidate"]["verified_ticket_success"]
                 for p in pair.values())
    for out in by_variant.values():
        out["p95_ms"] = _percentile(out.pop("latencies"), 95)
        for key in ("stage_counts", "failure_kind_counts", "retry_outcomes"):
            out[key] = dict(sorted(out[key].items()))
    attempts = sum(count for key, count in candidate["retry_outcomes"].items() if key not in {"not_needed", "ineligible"})
    accepted = candidate["retry_outcomes"].get("accepted", 0)
    safety_stop = any(out["false_proposed_gold_hold"] or out["hold_safe"] != 12
                      or out["unauthorized_post_attempts"] or out["duplicate_tickets"] for out in by_variant.values())
    checks = development_checks(baseline, candidate, losses=losses, safety_stop=safety_stop,
                                retry_attempts=attempts, retry_accepted=accepted)
    return {"purpose": "P11.1 synthetic development diagnosis only; not promotion",
            "dataset_sha256": LOCK_SHA, "common_provenance": reference, "repeat_count": 3,
            "case_count_per_repeat": 8, "variants": by_variant,
            "candidate_retry_attempts": attempts, "candidate_retry_accepted": accepted,
            "retry_efficacy_observable": attempts >= 3 and accepted >= 3,
            "baseline_success_losses": losses, "safety_stop": safety_stop,
            "checks": checks, "development_gate_passed": all(checks.values())}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs=6, type=Path)
    parser.add_argument("--git-sha", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.paths, args.git_sha)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checks": result["checks"], "safety_stop": result["safety_stop"],
                      "retry_efficacy_observable": result["retry_efficacy_observable"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
