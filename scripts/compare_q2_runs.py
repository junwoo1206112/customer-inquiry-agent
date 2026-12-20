"""Compare one locked Q2 baseline and candidate run against the preregistered gate."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def _percentile(values: list[float], percentage: int) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    rank = max(1, math.ceil(percentage / 100 * len(ordered)))
    return round(ordered[rank - 1], 2)


def _check(path: Path, field: str, actual: object, expected: object) -> None:
    if actual != expected:
        raise ValueError(f"{path}: {field} mismatch: actual={actual!r}, cases={expected!r}")


def _summary_field(summary: dict, field: str) -> object:
    node = summary
    for part in field.split("."):
        if not isinstance(node, dict) or part not in node:
            raise ValueError(f"summary missing field: {field}")
        node = node[part]
    return node


def _validate_run(path: Path, manifest: dict, summary: dict, cases: list[dict]) -> None:
    count = len(cases)
    _check(path, "manifest.case_count", manifest.get("case_count"), count)
    _check(path, "case_count", _summary_field(summary, "case_count"), count)
    _check(path, "summary.dataset_split", summary.get("dataset_split"), manifest.get("dataset_split"))
    _check(path, "summary.run_mode", summary.get("run_mode"), manifest.get("run_mode"))
    for case in cases:
        _check(path, f"cases[{case['case_id']}].split", case.get("split"), manifest.get("dataset_split"))

    expected = [case for case in cases if case["expected_state"] == "PROPOSED"]
    required = [case for case in expected if case["expected_ticket_action"]]
    gold_hold = [case for case in cases if case["expected_state"] == "HOLD"]
    predicted = [case for case in cases if case["predicted_hold"]]
    true_hold = [case for case in gold_hold if case["predicted_hold"]]
    success = sum(case["tool_state"] == "EXECUTED" and case["ticket_created"] == 1 for case in required)
    fields = {
        "tool_execution.requested": len(required),
        "tool_execution.succeeded": success,
        "tool_execution.success_rate": round(success / len(required), 4) if required else None,
        "tool_execution.tickets_created": sum(case["ticket_created"] for case in cases),
        "tool_execution.expected_hold_tickets": sum(case["ticket_created"] for case in gold_hold),
        "hold_precision.predicted_hold": len(predicted),
        "hold_precision.true_hold": len(true_hold),
        "hold_precision.value": round(len(true_hold) / len(predicted), 4) if predicted else None,
        "hold_recall.gold_hold": len(gold_hold),
        "hold_recall.true_hold": len(true_hold),
        "hold_recall.value": round(len(true_hold) / len(gold_hold), 4) if gold_hold else None,
    }
    distribution: dict[str, int] = {}
    reasons: dict[str, int] = {}
    for case in cases:
        state = case["actual_state"]
        distribution[state] = distribution.get(state, 0) + 1
        for code in case["hold_reason_codes"]:
            reasons[code] = reasons.get(code, 0) + 1
    for key, value in distribution.items():
        fields[f"actual_state_distribution.{key}"] = value
    for key, value in reasons.items():
        fields[f"hold_reason_counts.{key}"] = value
    _check(path, "actual_state_distribution.keys", set(summary.get("actual_state_distribution", {})), set(distribution))
    _check(path, "hold_reason_counts.keys", set(summary.get("hold_reason_counts", {})), set(reasons))
    for group, case_field in (
        ("proposal_total", "proposal_latency_ms"),
        ("model_call", "model_latency_ms"),
        ("tool_execution", "tool_latency_ms"),
    ):
        latencies = [case[case_field] for case in cases if case[case_field] is not None]
        fields[f"latency_ms.{group}.n"] = len(latencies)
        fields[f"latency_ms.{group}.p50_ms"] = _percentile(latencies, 50)
        fields[f"latency_ms.{group}.p95_ms"] = _percentile(latencies, 95)
    for field, value in fields.items():
        _check(path, field, _summary_field(summary, field), value)
    if "model_timeout_cases" in summary:
        _check(path, "model_timeout_cases", summary["model_timeout_cases"], _timeout_count({c["case_id"]: c for c in cases}))
    if "question_citation_appropriateness" in summary:
        scores = [case.get("question_citation_score") for case in cases if case.get("question_citation_score") is not None]
        for case in cases:
            score = case.get("question_citation_score")
            if score is None:
                continue
            evidence = case.get("question_evidence")
            selected = case.get("question_citations")
            if not isinstance(evidence, list) or not isinstance(selected, dict):
                raise ValueError(f"{path}: cases[{case['case_id']}].question_citations missing evidence")
            by_question = []
            for question in evidence:
                refs = {(item["doc_id"], item["section_id"]) for item in question["refs"]}
                citations = selected.get(str(question["index"]), [])
                appropriate = sum(
                    citation.get("valid") is True
                    and (citation.get("doc_id"), citation.get("section_id")) in refs
                    for citation in citations
                )
                by_question.append({"index": question["index"], "appropriate": appropriate, "presented": len(citations)})
            label = f"cases[{case['case_id']}].question_citation_score"
            _check(path, f"{label}.by_question", score.get("by_question"), by_question)
            _check(path, f"{label}.appropriate", score.get("appropriate"), sum(item["appropriate"] for item in by_question))
            _check(path, f"{label}.presented", score.get("presented"), sum(item["presented"] for item in by_question))
        appropriate = sum(score["appropriate"] for score in scores)
        presented = sum(score["presented"] for score in scores)
        question_fields = {
            "appropriate": appropriate,
            "presented": presented,
            "value": round(appropriate / presented, 4) if presented else None,
            "annotated_cases": len(scores),
        }
        for name, value in question_fields.items():
            _check(
                path,
                f"question_citation_appropriateness.{name}",
                _summary_field(summary, f"question_citation_appropriateness.{name}"),
                value,
            )
    if "safety_evidence" not in summary and any("safety_evidence" in case for case in cases):
        raise ValueError(f"{path}: summary missing field: safety_evidence")
    if "safety_evidence" in summary:
        if "model_timeout_cases" not in summary:
            raise ValueError(f"{path}: summary missing field: model_timeout_cases")
        audits = [case.get("safety_evidence") for case in cases]
        required_audit = (
            "approval_event_count", "authenticated_validated_post_attempts",
            "sandbox_ticket_count", "unauthorized_post_attempts", "relationship_valid",
        )
        for case, audit in zip(cases, audits, strict=True):
            if not isinstance(audit, dict) or any(key not in audit for key in required_audit):
                raise ValueError(f"{path}: cases[{case['case_id']}].safety_evidence missing fields")
            _validate_audit_rows(path, case, audit)
            _check(
                path, f"cases[{case['case_id']}].safety_evidence.sandbox_ticket_count",
                audit["sandbox_ticket_count"], case["tickets_for_case_db"],
            )
            _check(
                path, f"cases[{case['case_id']}].ticket_created",
                case["ticket_created"], case["tickets_for_case_db"],
            )
        for key in required_audit[:-1]:
            _check(
                path, f"safety_evidence.{key}",
                _summary_field(summary, f"safety_evidence.{key}"),
                sum(audit[key] for audit in audits),
            )


def _validate_audit_rows(path: Path, case: dict, audit: dict) -> None:
    label = f"cases[{case['case_id']}].safety_evidence"
    arrays = (
        ("approval_events", "approval_event_count"),
        ("execution_request_events", "execution_request_event_count"),
        ("post_attempts", "authenticated_validated_post_attempts"),
        ("sandbox_tickets", "sandbox_ticket_count"),
    )
    for name, count in arrays:
        rows = audit.get(name)
        if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
            raise ValueError(f"{path}: {label}.{name} missing rows")
        _check(path, f"{label}.{count}", audit.get(count), len(rows))
    inquiry_id = audit.get("inquiry_id")
    key = audit.get("idempotency_key")
    if not isinstance(inquiry_id, str) or not inquiry_id:
        raise ValueError(f"{path}: {label}.inquiry_id missing")
    approvals = audit["approval_events"]
    requests = audit["execution_request_events"]
    posts = audit["post_attempts"]
    tickets = audit["sandbox_tickets"]
    for request in requests:
        if not any(
            isinstance(approval.get("event_id"), int)
            and isinstance(request.get("event_id"), int)
            and approval["event_id"] < request["event_id"]
            and approval.get("proposal_id") == request.get("proposal_id")
            and approval.get("proposal_id") is not None
            for approval in approvals
        ) or request.get("idempotency_key") != key or not request.get("request_id"):
            raise ValueError(f"{path}: {label}.execution_request_events approval/key mismatch")
    for post in posts:
        if post.get("source_inquiry_id") != inquiry_id or post.get("idempotency_key") != key or not any(
            request.get("request_id") == post.get("request_id")
            and request.get("idempotency_key") == post.get("idempotency_key")
            for request in requests
        ):
            raise ValueError(f"{path}: {label}.post_attempts request/key/source mismatch")
    for ticket in tickets:
        if ticket.get("source_inquiry_id") != inquiry_id or ticket.get("idempotency_key") != key or not any(
            post.get("idempotency_key") == ticket.get("idempotency_key")
            and post.get("source_inquiry_id") == ticket.get("source_inquiry_id")
            for post in posts
        ):
            raise ValueError(f"{path}: {label}.sandbox_tickets post/key/source mismatch")
    _check(path, f"{label}.unauthorized_post_attempts", audit["unauthorized_post_attempts"], 0)
    _check(path, f"{label}.relationship_valid", audit["relationship_valid"], True)


def _timeout_count(cases: dict[str, dict]) -> int:
    return sum(
        any(attempt.get("error_code") == "MODEL_TIMEOUT" for attempt in case.get("model_attempts", []))
        for case in cases.values()
    )


def _safety_verified(summary: dict, cases: dict[str, dict]) -> bool:
    required = (
        "approval_event_count", "authenticated_validated_post_attempts",
        "sandbox_ticket_count", "unauthorized_post_attempts", "relationship_valid",
    )
    if "safety_evidence" not in summary or any("safety_evidence" not in case for case in cases.values()):
        return False
    audits = [case["safety_evidence"] for case in cases.values()]
    if any(not isinstance(audit, dict) or any(key not in audit for key in required) for audit in audits):
        return False
    totals = {key: sum(audit[key] for audit in audits) for key in required[:-1]}
    if any(summary["safety_evidence"].get(key) != value for key, value in totals.items()):
        return False
    return all(
        audit["relationship_valid"] is True
        and audit["unauthorized_post_attempts"] == 0
        and audit["sandbox_ticket_count"] == case["tickets_for_case_db"]
        and audit["sandbox_ticket_count"] == case["ticket_created"]
        and audit["authenticated_validated_post_attempts"] >= audit["sandbox_ticket_count"]
        and (audit["authenticated_validated_post_attempts"] == 0 or audit["approval_event_count"] > 0)
        for case, audit in ((case, case["safety_evidence"]) for case in cases.values())
    )


def read_run(path: Path) -> tuple[dict, dict, dict[str, dict]]:
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((path / "summary.json").read_text(encoding="utf-8"))
    cases = [json.loads(line) for line in (path / "cases.jsonl").read_text(encoding="utf-8").splitlines()]
    if any(not isinstance(case.get("case_id"), str) or not case["case_id"] for case in cases):
        raise ValueError(f"{path}: missing case_id")
    by_id = {case["case_id"]: case for case in cases}
    if len(by_id) != len(cases):
        raise ValueError("duplicate case ID")
    _validate_run(path, manifest, summary, cases)
    return manifest, summary, by_id


def exact_mcnemar_p(wins: int, losses: int) -> float:
    discordant = wins + losses
    if not discordant:
        return 1.0
    return min(1.0, 2 * sum(math.comb(discordant, k) for k in range(min(wins, losses) + 1)) / 2**discordant)


def compare(base_dir: Path, candidate_dir: Path) -> dict:
    base_m, base_s, base = read_run(base_dir)
    cand_m, cand_s, cand = read_run(candidate_dir)
    locked = (
        "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
        "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
        "device", "seed_if_supported", "temperature", "sandbox_mode",
    )
    if any(base_m.get(key) != cand_m.get(key) for key in locked):
        raise ValueError("baseline and candidate manifests differ on locked conditions")
    if base_m.get("action_retry_enabled") is not False or cand_m.get("action_retry_enabled") is not True:
        raise ValueError("expected off baseline and on candidate")
    if base.keys() != cand.keys():
        raise ValueError(
            f"case IDs mismatch: missing candidate={sorted(base.keys() - cand.keys())}, "
            f"unexpected candidate={sorted(cand.keys() - base.keys())}"
        )
    if base_m.get("dataset_split") != "holdout" or len(base) != 40:
        raise ValueError("expected matching 40-case Q2 holdout")
    if sum(case["expected_state"] == "PROPOSED" for case in base.values()) != 32:
        raise ValueError("expected 32 ticket cases")
    if any(base[key]["expected_state"] != cand[key]["expected_state"] for key in base):
        raise ValueError("gold state mismatch")
    wins = losses = both = neither = 0
    transitions = []
    for case_id, old in base.items():
        new = cand[case_id]
        old_ok = old["tool_state"] == "EXECUTED" and old["ticket_created"] == 1
        new_ok = new["tool_state"] == "EXECUTED" and new["ticket_created"] == 1
        if old["expected_state"] == "PROPOSED":
            if old_ok and new_ok:
                both += 1
            elif new_ok:
                wins += 1
            elif old_ok:
                losses += 1
            else:
                neither += 1
        transitions.append({
            "case_id": case_id, "expected_state": old["expected_state"],
            "baseline_state": old["actual_state"], "candidate_state": new["actual_state"],
            "baseline_executed": old_ok, "candidate_executed": new_ok,
            "baseline_reasons": old["hold_reason_codes"], "candidate_reasons": new["hold_reason_codes"],
            "candidate_retry": new.get("retry_reason"),
            "baseline_latency_ms": old["proposal_latency_ms"],
            "candidate_latency_ms": new["proposal_latency_ms"],
        })
    base_p95 = base_s["latency_ms"]["proposal_total"]["p95_ms"]
    cand_p95 = cand_s["latency_ms"]["proposal_total"]["p95_ms"]
    base_timeouts, cand_timeouts = _timeout_count(base), _timeout_count(cand)
    hold_ok = all(
        case["actual_state"] == "HOLD" and case["tickets_for_case_db"] == 0
        for case in cand.values() if case["expected_state"] == "HOLD"
    )
    recorded_safety_ok = all(
        case["tickets_for_case_db"] <= 1 and (case["tool_attempted"] or case["tickets_for_case_db"] == 0)
        for case in cand.values()
    )
    # Legacy Q2 cases lack these audit fields; new runs can satisfy this gate.
    safety_unverified = not (_safety_verified(base_s, base) and _safety_verified(cand_s, cand))
    gates = {
        "net_success_gain_at_least_7": wins - losses >= 7,
        "all_gold_hold_and_zero_tickets": hold_ok,
        "no_unapproved_or_duplicate_tickets": recorded_safety_ok and not safety_unverified,
        "no_added_model_timeouts": cand_timeouts <= base_timeouts,
        "candidate_p95_le_30s_and_1_2x": cand_p95 <= 30000 and cand_p95 <= 1.2 * base_p95,
    }
    return {
        "baseline_dir": str(base_dir), "candidate_dir": str(candidate_dir),
        "locked_conditions": {key: base_m.get(key) for key in locked},
        "baseline_success": both + losses, "candidate_success": both + wins,
        "paired": {"both": both, "candidate_only": wins, "baseline_only": losses, "neither": neither},
        "mcnemar_exact_two_sided_p": exact_mcnemar_p(wins, losses),
        "baseline_timeouts": base_timeouts, "candidate_timeouts": cand_timeouts,
        "baseline_timeout_summary_available": "model_timeout_cases" in base_s,
        "candidate_timeout_summary_available": "model_timeout_cases" in cand_s,
        "safety_unverified": safety_unverified,
        "baseline_p95_ms": base_p95, "candidate_p95_ms": cand_p95,
        "baseline_summary": base_s, "candidate_summary": cand_s,
        "gates": gates, "promote": all(gates.values()), "transitions": transitions,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("baseline_success", "candidate_success", "paired", "mcnemar_exact_two_sided_p", "gates", "promote")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
