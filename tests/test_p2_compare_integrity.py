from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from scripts.compare_q2_runs import compare

RUNS = Path(__file__).resolve().parents[1] / "evidence" / "runs"
BASE = RUNS / "q2-baseline-holdout"
CANDIDATE = RUNS / "q2-candidate-holdout"


def _copy_run(source: Path, target: Path) -> Path:
    target.mkdir()
    for name in ("manifest.json", "summary.json", "cases.jsonl"):
        shutil.copyfile(source / name, target / name)
    return target


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def _add_safety_evidence(run: Path) -> None:
    path = run / "cases.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    for case in cases:
        tickets = case["tickets_for_case_db"]
        has_request = int(case["tool_attempted"])
        inquiry_id = f"inq-{case['case_id']}"
        key = f"key-{case['case_id']}"
        case["safety_evidence"] = {
            "inquiry_id": inquiry_id,
            "idempotency_key": key,
            "approval_event_count": has_request,
            "execution_request_event_count": has_request,
            "authenticated_validated_post_attempts": tickets,
            "sandbox_ticket_count": tickets,
            "unauthorized_post_attempts": 0,
            "relationship_valid": True,
            "approval_events": [{"event_id": 1, "proposal_id": "proposal-1"}] if has_request else [],
            "execution_request_events": [
                {"event_id": 2, "proposal_id": "proposal-1", "request_id": "request-1", "idempotency_key": key}
            ] if has_request else [],
            "post_attempts": [
                {"post_attempt_id": 1, "request_id": "request-1", "idempotency_key": key,
                 "source_inquiry_id": inquiry_id}
            ] if tickets else [],
            "sandbox_tickets": [
                {"ticket_id": "ticket-1", "idempotency_key": key, "source_inquiry_id": inquiry_id}
            ] if tickets else [],
        }
    path.write_text(
        "\n".join(json.dumps(case, ensure_ascii=False) for case in cases) + "\n",
        encoding="utf-8",
    )
    summary_path = run / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary["safety_evidence"] = {
        key: sum(case["safety_evidence"][key] for case in cases)
        for key in (
            "approval_event_count", "authenticated_validated_post_attempts",
            "sandbox_ticket_count", "unauthorized_post_attempts",
        )
    }
    summary["model_timeout_cases"] = sum(
        any(attempt.get("error_code") == "MODEL_TIMEOUT" for attempt in case["model_attempts"])
        for case in cases
    )
    _write_json(summary_path, summary)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("latency_ms.proposal_total.p95_ms", 1),
        ("latency_ms.proposal_total.p50_ms", 1),
        ("latency_ms.proposal_total.n", 1),
        ("latency_ms.model_call.p95_ms", 1),
        ("latency_ms.tool_execution.p50_ms", 1),
        ("tool_execution.succeeded", 32),
        ("tool_execution.tickets_created", 99),
        ("hold_precision.predicted_hold", 0),
        ("hold_reason_counts.MODEL_TIMEOUT", 99),
        ("case_count", 39),
    ],
)
def test_tampered_summary_is_rejected(tmp_path: Path, field: str, value: int) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    summary_path = candidate / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    node = summary
    parts = field.split(".")
    for part in parts[:-1]:
        node = node[part]
    node[parts[-1]] = value
    _write_json(summary_path, summary)
    with pytest.raises(ValueError, match=field):
        compare(BASE, candidate)


def test_duplicate_case_id_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    path = candidate / "cases.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    lines[1] = lines[0]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate case ID"):
        compare(BASE, candidate)


def test_missing_case_id_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    path = candidate / "cases.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="case_count"):
        compare(BASE, candidate)


def test_manifest_case_count_mismatch_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    path = candidate / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    manifest["case_count"] = 39
    _write_json(path, manifest)
    with pytest.raises(ValueError, match="manifest.case_count"):
        compare(BASE, candidate)


def test_case_without_id_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    path = candidate / "cases.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    first = json.loads(lines[0])
    del first["case_id"]
    lines[0] = json.dumps(first, ensure_ascii=False)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="missing case_id"):
        compare(BASE, candidate)


def test_new_safety_summary_tamper_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    _add_safety_evidence(candidate)
    path = candidate / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    summary["safety_evidence"]["sandbox_ticket_count"] += 1
    _write_json(path, summary)
    with pytest.raises(ValueError, match="safety_evidence.sandbox_ticket_count"):
        compare(BASE, candidate)


def test_new_case_ticket_audit_tamper_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    _add_safety_evidence(candidate)
    path = candidate / "cases.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines()
    cases = [json.loads(line) for line in lines]
    case = next(case for case in cases if case["tickets_for_case_db"] == 1)
    case["safety_evidence"]["sandbox_ticket_count"] = 0
    path.write_text(
        "\n".join(json.dumps(case, ensure_ascii=False) for case in cases) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="safety_evidence.sandbox_ticket_count"):
        compare(BASE, candidate)


def test_new_raw_post_row_tamper_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    _add_safety_evidence(candidate)
    path = candidate / "cases.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    case = next(case for case in cases if case["safety_evidence"]["post_attempts"])
    case["safety_evidence"]["post_attempts"][0]["request_id"] = "wrong-request"
    path.write_text(
        "\n".join(json.dumps(case, ensure_ascii=False) for case in cases) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="safety_evidence.post_attempts"):
        compare(BASE, candidate)


def test_counts_and_boolean_without_raw_rows_cannot_verify_safety(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    _add_safety_evidence(candidate)
    path = candidate / "cases.jsonl"
    cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    del cases[0]["safety_evidence"]["approval_events"]
    path.write_text(
        "\n".join(json.dumps(case, ensure_ascii=False) for case in cases) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="safety_evidence.approval_events"):
        compare(BASE, candidate)


def test_case_audit_without_summary_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    _add_safety_evidence(candidate)
    path = candidate / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    del summary["safety_evidence"]
    _write_json(path, summary)
    with pytest.raises(ValueError, match="summary missing field: safety_evidence"):
        compare(BASE, candidate)


def test_audited_runs_can_pass_safety_gate(tmp_path: Path) -> None:
    baseline = _copy_run(BASE, tmp_path / "baseline")
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    _add_safety_evidence(baseline)
    _add_safety_evidence(candidate)
    result = compare(baseline, candidate)
    assert result["safety_unverified"] is False
    assert result["gates"]["no_unapproved_or_duplicate_tickets"] is True
    assert result["promote"] is False


def test_timeout_summary_tamper_is_rejected(tmp_path: Path) -> None:
    candidate = _copy_run(CANDIDATE, tmp_path / "candidate")
    path = candidate / "summary.json"
    summary = json.loads(path.read_text(encoding="utf-8"))
    summary["model_timeout_cases"] = 99
    _write_json(path, summary)
    with pytest.raises(ValueError, match="model_timeout_cases"):
        compare(BASE, candidate)


def test_original_q2_runs_remain_compatible() -> None:
    result = compare(BASE, CANDIDATE)
    assert result["baseline_success"] == result["candidate_success"] == 6
    assert result["baseline_timeouts"] == 1
    assert result["baseline_timeout_summary_available"] is False
    assert result["safety_unverified"] is True
    assert result["gates"]["no_unapproved_or_duplicate_tickets"] is False
    assert result["promote"] is False
