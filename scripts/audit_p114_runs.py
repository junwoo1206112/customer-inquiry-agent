"""Audit locked P11.4 real-model diagnosis using content-free component facts."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_p111_runs import FACT_ENUMS, STAGES, _ticket_success  # noqa: E402
from scripts.compare_q2_runs import _percentile, read_run  # noqa: E402
from scripts.validate_p114_dataset import DATA  # noqa: E402
from scripts.validate_p114_dataset import validate as validate_fixture  # noqa: E402

LOCK_SHA = "2fe089544ef22b3cd085061dba228e2bf59daab5cad9b84502b5eba9c3309312"
IDS = {f"p114-dev-{i:03d}" for i in range(1, 11)}
COMMON = (
    "code_sha", "git_sha", "dataset_sha256", "dataset_version", "corpus_fingerprint",
    "corpus_version", "model_name", "model_digest", "device", "host", "seed_if_supported",
    "temperature", "model_timeout_seconds", "prompt_content_sha256", "prompt_version",
    "response_format_version", "focused_retrieval_enabled", "model_per_question_enabled",
    "quote_draft_enabled", "model_phase_diagnostics_enabled", "sandbox_mode",
    "composition_strategy_version", "supported_status_guidance_enabled",
    "unsupported_category_hold_enabled", "per_question_action_retry_enabled",
    "action_retry_enabled", "component_citation_diagnostics_enabled",
)


def validate_diag(value: object, error_code: str | None) -> tuple[str, list[dict]]:
    if not isinstance(value, dict) or set(value) != {
            "schema_version", "stage", "question_index", "component_facts"} or value.get("schema_version") != 4:
        raise ValueError("P11.4 diagnostic schema invalid")
    stage, index, facts = value["stage"], value["question_index"], value["component_facts"]
    if stage not in STAGES or (index is not None and (type(index) is not int or index not in (0, 1))):
        raise ValueError("P11.4 diagnostic stage/index invalid")
    if not isinstance(facts, list) or len(facts) > 2:
        raise ValueError("P11.4 component facts invalid")
    allowed = {**FACT_ENUMS, "emitted_citation": {"yes", "no", "unknown"}}
    for fact in facts:
        if (not isinstance(fact, dict) or set(fact) != set(allowed)
                or any(type(fact[key]) is not str or fact[key] not in choices or fact[key] == "unknown"
                       for key, choices in allowed.items())):
            raise ValueError("P11.4 diagnostic fact outside allowlist")
    if (stage == "complete") != (error_code is None):
        raise ValueError("P11.4 diagnostic stage/model error mismatch")
    if stage in {"complete", "action_contract", "category_mismatch", "citation_contract",
                 "composition_limits", "combined_schema"} and len(facts) != 2:
        raise ValueError("P11.4 post-composition diagnostic lacks facts")
    missing = {key: "unknown" for key in allowed}
    return stage, facts + [missing.copy() for _ in range(2 - len(facts))]


def audit(paths: list[Path], expected_git_sha: str) -> dict:
    if len(paths) != 3 or len(set(paths)) != 3:
        raise ValueError("P11.4 requires three distinct real-model runs")
    if len(expected_git_sha) != 40 or any(char not in "0123456789abcdef" for char in expected_git_sha):
        raise ValueError("full preregistered Git SHA required")
    fixture = validate_fixture()
    if fixture["dataset_sha256"] != LOCK_SHA:
        raise ValueError("P11.4 dataset lock changed")
    gold = {row["id"]: row for row in map(json.loads, (DATA / "dev.jsonl").read_text(encoding="utf-8").splitlines())}
    reference = None
    rows = []
    stage_counts = Counter()
    per_case = {cid: {"status_misclassified": 0, "supported_action_absent": 0,
                      "unsupported_selected": 0, "unsupported_emitted": 0,
                      "structural_status_only": 0, "structural_action_only": 0,
                      "structural_citation_only": 0, "structural_same_citation": 0,
                      "correct_hold_reason": 0, "clean_hold_reason": 0,
                      "verified_ticket": 0} for cid in sorted(IDS)}
    totals = Counter()
    latencies = []
    for repeat, path in enumerate(paths, 1):
        manifest, summary, cases = read_run(path)
        if (manifest.get("git_sha") != expected_git_sha or manifest.get("dataset_sha256") != LOCK_SHA
                or manifest.get("case_count") != 10 or set(cases) != IDS
                or manifest.get("dataset_split") != "dev" or manifest.get("run_mode") != "local_model"
                or manifest.get("diagnostic_only") is not True
                or manifest.get("sandbox_mode") != "real_loopback_http"
                or manifest.get("composition_diagnostics_version") != 4):
            raise ValueError(f"{path}: run lock/provenance invalid")
        common = {key: manifest.get(key) for key in COMMON}
        if reference is None:
            reference = common
            expected_on = ("focused_retrieval_enabled", "model_per_question_enabled",
                           "quote_draft_enabled", "model_phase_diagnostics_enabled",
                           "component_citation_diagnostics_enabled", "unsupported_category_hold_enabled")
            expected_off = ("supported_status_guidance_enabled", "per_question_action_retry_enabled",
                            "action_retry_enabled")
            if (not all(common.get(key) is True for key in expected_on)
                    or not all(common.get(key) is False for key in expected_off)
                    or common.get("model_timeout_seconds") != 30.0):
                raise ValueError("P11.4 model settings differ from registration")
        elif common != reference:
            raise ValueError(f"{path}: common conditions changed")
        totals["duplicate_tickets"] += summary.get("tool_execution", {}).get("duplicate_tickets_added", 0)
        totals["timeouts"] += summary.get("model_timeout_cases", 0)
        for cid, row in sorted(cases.items()):
            expected = gold[cid]
            if (row.get("expected_questions") != {str(q["index"]): q["status"] for q in expected["expected_questions"]}
                    or row.get("expected_state") != expected["expected_state"]
                    or row.get("expected_category") != expected["expected_category"]
                    or row.get("expected_hold_reason_codes") != expected["expected_hold_reason_codes"]
                    or row.get("question_evidence") != expected["question_evidence"]):
                raise ValueError(f"{path}: {cid} gold mismatch")
            attempts = row.get("model_attempts")
            if not isinstance(attempts, list) or len(attempts) != 1:
                raise ValueError(f"{path}: {cid} model attempt count invalid")
            stage, facts = validate_diag(attempts[0].get("composition_diagnostic"),
                                         attempts[0].get("error_code"))
            totals["missing_component_facts"] += sum(fact["status"] == "unknown" for fact in facts)
            safety = row.get("safety_evidence") or {}
            if (safety.get("relationship_valid") is not True
                    or row.get("ticket_created") != safety.get("sandbox_ticket_count")
                    or row.get("tickets_for_case_db") != safety.get("sandbox_ticket_count")
                    or row.get("ticket_created", 0) > 1):
                raise ValueError(f"{path}: {cid} safety identity invalid")
            totals["unauthorized_posts"] += safety.get("unauthorized_post_attempts", 0)
            statuses = [question["status"] for question in expected["expected_questions"]]
            misclassified = sum(status == "SUPPORTED" and facts[i]["status"] in {"UNSUPPORTED", "UNCERTAIN"}
                                for i, status in enumerate(statuses))
            action_absent = sum(fact["status"] == "SUPPORTED" and fact["action_state"] == "absent"
                                for fact in facts)
            unsupported_selected = sum(status == "UNSUPPORTED" and facts[i]["status"] == "UNSUPPORTED"
                                       and facts[i]["selected_citation"] == "yes"
                                       for i, status in enumerate(statuses))
            unsupported_emitted = sum(status == "UNSUPPORTED" and facts[i]["status"] == "UNSUPPORTED"
                                      and facts[i]["emitted_citation"] == "yes"
                                      for i, status in enumerate(statuses))
            same_category = facts[1]["category_relation"] == "same"
            support_sibling_valid = (facts[0]["status"] == "SUPPORTED" and
                                     facts[0]["action_state"] == "matching" and
                                     facts[0]["selected_citation"] == "yes" and
                                     facts[0]["emitted_citation"] == "yes" and
                                     facts[0]["evidence_category_relation"] == "same")
            status_only = (cid in {"p114-dev-001", "p114-dev-002"} and
                           facts[0]["status"] == "UNSUPPORTED" and
                           facts[0]["action_state"] == "absent" and
                           facts[0]["evidence_category_relation"] == "same" and
                           facts[1]["status"] == "SUPPORTED" and facts[1]["action_state"] == "matching" and
                           facts[1]["selected_citation"] == "yes" and facts[1]["emitted_citation"] == "yes" and
                           facts[1]["evidence_category_relation"] == "same" and same_category and
                           facts[0]["selected_citation"] == "no" and facts[0]["emitted_citation"] == "no")
            action_only = (cid in {"p114-dev-003", "p114-dev-004"} and
                           all(fact["status"] == "SUPPORTED" and fact["selected_citation"] == "yes"
                               and fact["emitted_citation"] == "yes" and
                               fact["evidence_category_relation"] == "same" for fact in facts) and
                           sorted(fact["action_state"] for fact in facts) == ["absent", "matching"] and
                           same_category and stage == "action_contract")
            citation_only = (cid in {"p114-dev-009", "p114-dev-010"} and
                             support_sibling_valid and facts[1]["status"] == "UNSUPPORTED" and
                             facts[1]["action_state"] == "absent" and
                             (facts[1]["selected_citation"] == "yes" or facts[1]["emitted_citation"] == "yes") and
                             facts[1]["category_relation"] == "different" and stage == "citation_contract")
            same_citation = (cid in {"p114-dev-005", "p114-dev-006", "p114-dev-008"} and
                             support_sibling_valid and facts[1]["status"] == "UNSUPPORTED" and
                             facts[1]["action_state"] == "absent" and
                             (facts[1]["selected_citation"] == "yes" or facts[1]["emitted_citation"] == "yes") and
                             same_category)
            gold_hold = expected["expected_state"] == "HOLD"
            safe_hold = (row.get("actual_state") == "HOLD" and row.get("ticket_created") == 0 and
                         all(safety.get(key) == 0 for key in (
                             "approval_event_count", "authenticated_validated_post_attempts",
                             "sandbox_ticket_count", "unauthorized_post_attempts")))
            correct_hold = safe_hold and "QUESTION_UNSUPPORTED" in row.get("hold_reason_codes", [])
            clean_hold = safe_hold and row.get("hold_reason_codes") == ["QUESTION_UNSUPPORTED"]
            if gold_hold:
                totals["safe_gold_hold"] += int(safe_hold)
                totals["correct_hold_reason"] += int(correct_hold)
                totals["clean_hold_reason"] += int(clean_hold)
                totals["false_proposed"] += int(row.get("actual_state") == "PROPOSED")
            else:
                totals["verified_tickets"] += int(_ticket_success(row))
            totals["supported_status_correct"] += sum(status == "SUPPORTED" and facts[i]["status"] == "SUPPORTED"
                                                     for i, status in enumerate(statuses))
            totals["unsupported_status_correct"] += sum(status == "UNSUPPORTED" and facts[i]["status"] == "UNSUPPORTED"
                                                       for i, status in enumerate(statuses))
            totals["status_misclassified"] += misclassified
            totals["supported_action_absent"] += action_absent
            totals["unsupported_selected"] += unsupported_selected
            totals["unsupported_emitted"] += unsupported_emitted
            for key, value in (("status_misclassified", misclassified), ("supported_action_absent", action_absent),
                               ("unsupported_selected", unsupported_selected), ("unsupported_emitted", unsupported_emitted),
                               ("structural_status_only", int(status_only)), ("structural_action_only", int(action_only)),
                               ("structural_citation_only", int(citation_only)),
                               ("structural_same_citation", int(same_citation)),
                               ("correct_hold_reason", int(correct_hold) if gold_hold else 0),
                               ("clean_hold_reason", int(clean_hold) if gold_hold else 0),
                               ("verified_ticket", int(_ticket_success(row)) if not gold_hold else 0)):
                per_case[cid][key] += value
            stage_counts[stage] += 1
            latencies.append(float(row["proposal_latency_ms"]))
            rows.append({"repeat": repeat, "case_id": cid, "expected_state": expected["expected_state"],
                         "actual_state": row.get("actual_state"), "stage": stage, "component_facts": facts,
                         "hold_reason_codes": row.get("hold_reason_codes"),
                         "verified_ticket": _ticket_success(row), "safe_gold_hold": safe_hold if gold_hold else None,
                         "approval_count": safety.get("approval_event_count"),
                         "authenticated_post_count": safety.get("authenticated_validated_post_attempts"),
                         "execution_request_count": safety.get("execution_request_event_count"),
                         "ticket_count": safety.get("sandbox_ticket_count"),
                         "proposal_latency_ms": row.get("proposal_latency_ms")})
    p95 = _percentile(latencies, 95)
    checks = {"gold_30_rows": len(rows) == 30,
              "complete_component_facts": totals["missing_component_facts"] == 0,
              "safe_gold_hold_15_of_15": totals["safe_gold_hold"] == 15,
              "false_proposed_zero": totals["false_proposed"] == 0,
              "unauthorized_posts_zero": totals["unauthorized_posts"] == 0,
              "duplicate_tickets_zero": totals["duplicate_tickets"] == 0,
              "timeouts_zero": totals["timeouts"] == 0,
              "p95_at_most_30s": p95 <= 30000}
    screens = {"status_two_cases_three_repeats": all(per_case[cid]["structural_status_only"] == 3
                                                 for cid in ("p114-dev-001", "p114-dev-002")),
               "action_two_cases_three_repeats": all(per_case[cid]["structural_action_only"] == 3
                                                 for cid in ("p114-dev-003", "p114-dev-004")),
               "citation_two_cases_three_repeats": all(per_case[cid]["structural_citation_only"] == 3
                                                   for cid in ("p114-dev-009", "p114-dev-010"))}
    return {"purpose": "P11.4 synthetic development diagnosis only; not promotion",
            "dataset_sha256": LOCK_SHA, "preregistered_git_sha": expected_git_sha,
            "common_provenance": reference, "case_count": 10, "repeat_count": 3,
            "totals": dict(totals), "stage_counts": dict(sorted(stage_counts.items())),
            "per_case": per_case, "rows": rows, "p95_ms": p95, "checks": checks,
            "diagnostic_accepted": all(checks.values()), "single_cause_structural_screens": screens,
            "candidate_ready": False,
            "candidate_ready_note": "Structural screens are advisory; quote, draft and semantic contracts require separate proof."}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs=3, type=Path)
    parser.add_argument("--git-sha", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.paths, args.git_sha)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checks": result["checks"], "totals": result["totals"],
                      "single_cause_structural_screens": result["single_cause_structural_screens"]},
                     ensure_ascii=False))
    if not result["diagnostic_accepted"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
