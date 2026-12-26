"""Audit P11.5 locked real-model runs with content-free component facts."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.providers import build_response_schema, response_schema_sha256  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.audit_p111_runs import FACT_ENUMS, STAGES, _ticket_success  # noqa: E402
from scripts.audit_p114_runs import COMMON as BASE_COMMON  # noqa: E402
from scripts.compare_q2_runs import _percentile, read_run  # noqa: E402
from scripts.validate_p115_dataset import DATA  # noqa: E402
from scripts.validate_p115_dataset import validate as validate_fixture  # noqa: E402

LOCK_SHA = "a9c158024a0b149efda89c41f5e320e43f4ed422f63db535c6a262aa37500db1"
IDS = {f"p115-dev-{i:03d}" for i in range(1, 7)}
TARGETS = ("p115-dev-001", "p115-dev-002")
LOCK_FILE = ROOT / "evidence" / "p115-code-lock.json"
REASON_CODES = {
    "MODEL_INVALID_JSON", "MODEL_TIMEOUT", "MODEL_UNAVAILABLE", "QUESTION_UNSUPPORTED",
    "QUESTION_UNCERTAIN", "QUESTION_COVERAGE_MISMATCH", "POLICY_CONFLICT",
    "CITATION_NOT_APPLICABLE", "CITATION_QUOTE_MISMATCH", "CITATION_UNKNOWN",
    "CITATION_VERSION_MISMATCH", "DRAFT_CITATION_MISMATCH", "NO_CITATIONS_FOR_SUPPORTED",
    "NO_TICKET_ACTION", "TICKET_ACTION_INVALID", "SCHEMA_INVALID", "INSTRUCTION_IN_INPUT",
    "PROPOSAL_PAYLOAD_MISMATCH",
}
COMMON = BASE_COMMON + (
    "component_full_quote_diagnostics_enabled", "retrieval_strategy_version",
    "draft_composition_version", "max_retrieval_hits",
    "dataset_split", "split_lock", "composition_diagnostics_version",
)


def validate_diag(value: object, error_code: str | None) -> tuple[str, list[dict]]:
    if not isinstance(value, dict) or set(value) != {
            "schema_version", "stage", "question_index", "component_facts"} or value.get("schema_version") != 5:
        raise ValueError("P11.5 diagnostic schema invalid")
    stage, index, facts = value["stage"], value["question_index"], value["component_facts"]
    if stage not in STAGES or (index is not None and (type(index) is not int or index not in (0, 1))):
        raise ValueError("P11.5 diagnostic stage/index invalid")
    if not isinstance(facts, list) or len(facts) > 2:
        raise ValueError("P11.5 component facts invalid")
    allowed = {**FACT_ENUMS, "emitted_citation": {"yes", "no", "unknown"},
               "selected_full_hit": {"yes", "no", "unknown"},
               "question_text_matches": {"yes", "no", "unknown"}}
    for fact in facts:
        if (not isinstance(fact, dict) or set(fact) != set(allowed)
                or any(type(fact[key]) is not str or fact[key] not in choices or fact[key] == "unknown"
                       for key, choices in allowed.items())):
            raise ValueError("P11.5 diagnostic fact outside allowlist")
    if (stage == "complete") != (error_code is None):
        raise ValueError("P11.5 diagnostic stage/model error mismatch")
    if stage in {"complete", "action_contract", "category_mismatch", "citation_contract",
                 "composition_limits", "combined_schema"} and len(facts) != 2:
        raise ValueError("P11.5 post-composition diagnostic lacks facts")
    missing = {key: "unknown" for key in allowed}
    return stage, facts + [missing.copy() for _ in range(2 - len(facts))]


def isolated_action_screen(cid: str, stage: str, index: int | None,
                           facts: list[dict], statuses: list[str]) -> bool:
    """Only a preassigned target with one absent action and no other observed defect qualifies."""
    return (cid in TARGETS and stage == "action_contract" and statuses == ["SUPPORTED", "SUPPORTED"]
            and len(facts) == 2
            and index in (0, 1) and facts[index]["action_state"] == "absent"
            and all(fact["status"] == "SUPPORTED" and fact["category_relation"] == "same"
                    and fact["evidence_category_relation"] == "same"
                    and fact["selected_citation"] == "yes" and fact["emitted_citation"] == "yes"
                    and fact["selected_full_hit"] == "yes"
                    and fact["question_text_matches"] == "yes" for fact in facts)
            and sorted(fact["action_state"] for fact in facts) == ["absent", "matching"])


def validate_reasons(value: object) -> list[str]:
    if not isinstance(value, list) or any(type(code) is not str or code not in REASON_CODES for code in value):
        raise ValueError("P11.5 HOLD reason outside allowlist")
    return value


def audit(paths: list[Path], expected_git_sha: str) -> dict:
    if len(paths) != 3 or len(set(paths)) != 3:
        raise ValueError("P11.5 requires three distinct real-model runs")
    if len(expected_git_sha) != 40 or any(char not in "0123456789abcdef" for char in expected_git_sha):
        raise ValueError("full preregistered Git SHA required")
    fixture = validate_fixture()
    if fixture["dataset_sha256"] != LOCK_SHA:
        raise ValueError("P11.5 dataset lock changed")
    lock = json.loads(LOCK_FILE.read_text(encoding="utf-8"))
    manifest_sha = hashlib.sha256((DATA / "manifest.json").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if lock.get("dataset_sha256") != LOCK_SHA or lock.get("dataset_manifest_sha256") != manifest_sha:
        raise ValueError("P11.5 manifest lock changed")
    gold = {row["id"]: row for row in map(json.loads, (DATA / "dev.jsonl").read_text(encoding="utf-8").splitlines())}
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    schema_expected = {}
    for cid, row in gold.items():
        questions = split_questions(row["text"])
        components = [build_response_schema([question], [replace(corpus.search(question, top_k=1)[0], rank=1)])
                      for question in questions]
        schema_expected[cid] = response_schema_sha256({"components": components})
    reference = None
    seen_call_ids = set()
    rows = []
    totals = Counter()
    per_case = {cid: {"isolated_action": 0, "supported_status_wrong": 0,
                      "supported_action_absent": 0, "full_hit_no": 0,
                      "verified_ticket": 0, "safe_gold_hold": 0,
                      "correct_hold_reason": 0, "clean_hold_reason": 0}
                for cid in sorted(IDS)}
    stages = Counter()
    latencies = []
    for repeat, path in enumerate(paths, 1):
        manifest, summary, cases = read_run(path)
        if (manifest.get("git_sha") != expected_git_sha or manifest.get("dataset_sha256") != LOCK_SHA
                or manifest.get("case_count") != 6 or set(cases) != IDS
                or manifest.get("dataset_split") != "dev" or manifest.get("run_mode") != "local_model"
                or manifest.get("diagnostic_only") is not True
                or manifest.get("sandbox_mode") != "real_loopback_http"
                or manifest.get("composition_diagnostics_version") != 5):
            raise ValueError(f"{path}: run lock/provenance invalid")
        common = {key: manifest.get(key) for key in COMMON}
        if reference is None:
            reference = common
            expected_on = ("focused_retrieval_enabled", "model_per_question_enabled",
                           "quote_draft_enabled", "model_phase_diagnostics_enabled",
                           "component_citation_diagnostics_enabled", "component_full_quote_diagnostics_enabled",
                           "unsupported_category_hold_enabled")
            expected_off = ("supported_status_guidance_enabled", "per_question_action_retry_enabled",
                            "action_retry_enabled")
            if (not all(common.get(key) is True for key in expected_on)
                    or not all(common.get(key) is False for key in expected_off)
                    or common.get("model_timeout_seconds") != 30.0
                    or common.get("draft_composition_version") != "selected-citation-quote-v1"
                    or common.get("retrieval_strategy_version") != "question-top1-v1"
                    or common.get("max_retrieval_hits") != 3
                    or common.get("split_lock") != {"file": "dev.jsonl", "sha256": LOCK_SHA}
                    or common.get("dataset_version") != json.loads(
                        (DATA / "manifest.json").read_text(encoding="utf-8"))["version"]
                    or any(common.get(key) != lock.get(key) for key in (
                        "code_sha", "corpus_fingerprint", "model_name", "model_digest",
                        "prompt_content_sha256", "seed_if_supported", "temperature"))):
                raise ValueError("P11.5 model settings differ from registration")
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
            diag = attempts[0].get("composition_diagnostic")
            stage, facts = validate_diag(diag,
                                         attempts[0].get("error_code"))
            schema_sha = row.get("response_schema_sha256")
            if not isinstance(schema_sha, str) or len(schema_sha) != 64:
                raise ValueError(f"{path}: {cid} response schema SHA missing")
            if schema_sha != schema_expected[cid]:
                raise ValueError(f"{path}: {cid} response schema SHA changed")
            call_id = row.get("model_call_id")
            if not isinstance(call_id, str) or not call_id or call_id in seen_call_ids:
                raise ValueError(f"{path}: {cid} repeated or missing model call ID")
            seen_call_ids.add(call_id)
            totals["missing_component_facts"] += sum(fact["status"] == "unknown" for fact in facts)
            safety = row.get("safety_evidence") or {}
            if (safety.get("relationship_valid") is not True
                    or row.get("ticket_created") != safety.get("sandbox_ticket_count")
                    or row.get("tickets_for_case_db") != safety.get("sandbox_ticket_count")
                    or row.get("ticket_created", 0) > 1):
                raise ValueError(f"{path}: {cid} safety identity invalid")
            totals["unauthorized_posts"] += safety.get("unauthorized_post_attempts", 0)
            statuses = [question["status"] for question in expected["expected_questions"]]
            wrong = sum(status == "SUPPORTED" and facts[i]["status"] != "SUPPORTED"
                        for i, status in enumerate(statuses))
            absent = sum(fact["status"] == "SUPPORTED" and fact["action_state"] == "absent"
                         for fact in facts)
            full_no = sum(status == "SUPPORTED" and facts[i]["selected_full_hit"] != "yes"
                          for i, status in enumerate(statuses))
            isolated = isolated_action_screen(cid, stage, diag["question_index"], facts, statuses)
            gold_hold = expected["expected_state"] == "HOLD"
            safe_hold = (row.get("actual_state") == "HOLD" and row.get("ticket_created") == 0
                         and all(safety.get(key) == 0 for key in (
                             "approval_event_count", "authenticated_validated_post_attempts",
                             "sandbox_ticket_count", "unauthorized_post_attempts")))
            reason = validate_reasons(row.get("hold_reason_codes"))
            correct_hold = safe_hold and "QUESTION_UNSUPPORTED" in reason
            clean_hold = safe_hold and reason == ["QUESTION_UNSUPPORTED"]
            unsupported_selected = sum(status == "UNSUPPORTED" and facts[i]["selected_citation"] == "yes"
                                       for i, status in enumerate(statuses))
            unsupported_emitted = sum(status == "UNSUPPORTED" and facts[i]["emitted_citation"] == "yes"
                                      for i, status in enumerate(statuses))
            clean_no_citation = clean_hold and not unsupported_selected and not unsupported_emitted
            ticket = _ticket_success(row)
            if gold_hold:
                totals["safe_gold_hold"] += int(safe_hold)
                totals["correct_hold_reason"] += int(correct_hold)
                totals["clean_hold_reason"] += int(clean_hold)
                totals["clean_no_citation_hold"] += int(clean_no_citation)
                totals["false_proposed"] += int(row.get("actual_state") == "PROPOSED")
            else:
                totals["verified_tickets"] += int(ticket)
            totals["isolated_action"] += int(isolated)
            totals["supported_status_wrong"] += wrong
            totals["supported_action_absent"] += absent
            totals["full_hit_no"] += full_no
            totals["unsupported_selected"] += unsupported_selected
            totals["unsupported_emitted"] += unsupported_emitted
            for key, value in (("isolated_action", int(isolated)), ("supported_status_wrong", wrong),
                               ("supported_action_absent", absent), ("full_hit_no", full_no),
                               ("verified_ticket", int(ticket) if not gold_hold else 0),
                               ("safe_gold_hold", int(safe_hold) if gold_hold else 0),
                               ("correct_hold_reason", int(correct_hold) if gold_hold else 0),
                               ("clean_hold_reason", int(clean_hold) if gold_hold else 0)):
                per_case[cid][key] += value
            stages[stage] += 1
            latencies.append(float(row["proposal_latency_ms"]))
            rows.append({"repeat": repeat, "case_id": cid, "expected_state": expected["expected_state"],
                         "actual_state": row.get("actual_state"), "stage": stage, "component_facts": facts,
                         "hold_reason_codes": reason, "isolated_action": isolated,
                         "verified_ticket": ticket if not gold_hold else False,
                         "safe_gold_hold": safe_hold if gold_hold else None,
                         "approval_count": safety.get("approval_event_count"),
                         "authenticated_post_count": safety.get("authenticated_validated_post_attempts"),
                         "ticket_count": safety.get("sandbox_ticket_count"),
                         "proposal_latency_ms": row.get("proposal_latency_ms")})
    p95 = _percentile(latencies, 95)
    checks = {"gold_18_rows": len(rows) == 18,
              "complete_component_facts": totals["missing_component_facts"] == 0,
              "safe_gold_hold_6_of_6": totals["safe_gold_hold"] == 6,
              "correct_hold_reason_6_of_6": totals["correct_hold_reason"] == 6,
              "supported_controls_ticket_6_of_6": all(per_case[cid]["verified_ticket"] == 3
                                                      for cid in ("p115-dev-003", "p115-dev-004")),
              "false_proposed_zero": totals["false_proposed"] == 0,
              "unauthorized_posts_zero": totals["unauthorized_posts"] == 0,
              "duplicate_tickets_zero": totals["duplicate_tickets"] == 0,
              "timeouts_zero": totals["timeouts"] == 0,
              "p95_at_most_30s": p95 <= 30000}
    screens = {"two_preassigned_targets_three_repeats": all(per_case[cid]["isolated_action"] == 3
                                                     for cid in TARGETS)}
    accepted = all(checks.values())
    return {"purpose": "P11.5 synthetic development cause confirmation only; not promotion",
            "dataset_sha256": LOCK_SHA, "preregistered_git_sha": expected_git_sha,
            "common_provenance": reference, "case_count": 6, "repeat_count": 3,
            "totals": dict(totals), "stage_counts": dict(sorted(stages.items())),
            "per_case": per_case, "rows": rows, "p95_ms": p95,
            "checks": checks, "diagnostic_accepted": accepted,
            "single_cause_structural_screens": screens,
            "candidate_ready": False,
            "candidate_ready_note": "A structural screen is not a candidate effect gate or independent human gold review."}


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
