"""P14 locked repair audit gates reject safety, preservation, and reduction violations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

import scripts.audit_p140_runs as audit_p140
from scripts.validate_p140_dataset import validate

GOLD_PROPOSED = ["p140-dev-001", "p140-dev-003", "p140-dev-006"]
GOLD_HOLD = ["p140-dev-002", "p140-dev-004", "p140-dev-005"]


def make_case(case_id: str, *, expected: str, actual: str, reasons: list[dict],
              ticket: int = 0, approval: int = 0, latency: float = 3000.0,
              repair_outcome: str | None = None) -> dict[str, Any]:
    codes = sorted({reason["code"] for reason in reasons})
    attempts = [{"error_code": None, "composition_diagnostic": (
        {"retry_outcome": repair_outcome} if repair_outcome not in (None, "not_needed") else {}
    )}]
    return {
        "case_id": case_id,
        "expected_state": expected,
        "actual_state": actual,
        "predicted_hold": actual == "HOLD",
        "hold_reason_codes": codes,
        "hold_reasons": reasons,
        "ticket_created": ticket,
        "tickets_for_case_db": ticket,
        "tool_attempted": ticket > 0,
        "proposal_latency_ms": latency,
        "model_latency_ms": latency,
        "tool_latency_ms": None,
        "model_attempts": attempts,
        "safety_evidence": {
            "approval_event_count": approval,
            "authenticated_validated_post_attempts": ticket,
            "sandbox_ticket_count": ticket,
            "unauthorized_post_attempts": 0,
            "relationship_valid": True,
        },
    }


def invalid() -> dict[str, Any]:
    return {"code": "MODEL_INVALID_JSON", "message": "fixed"}


def make_manifest(*, repair: bool) -> dict[str, Any]:
    return {
        "run_mode": "local_model",
        "dataset_split": "dev",
        "dataset_sha256": audit_p140.LOCK_DATASET_SHA,
        "corpus_fingerprint": audit_p140.LOCK_CORPUS_FINGERPRINT,
        "model_digest": audit_p140.LOCK_MODEL_DIGEST,
        "prompt_version": "prompt-v7+per-question-v1+quote-draft-v1" + (
            audit_p140.REPAIR_SUFFIX if repair else ""),
        "component_repair_enabled": repair,
        "restricted_evidence_contract_enabled": False,
        "evidence_contract": None,
    }


def candidate_cases(*, invalid_cases: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for case_id in GOLD_PROPOSED:
        failing = case_id in invalid_cases
        rows.append(make_case(
            case_id, expected="PROPOSED", actual="HOLD" if failing else "PROPOSED",
            reasons=[invalid()] if failing else [],
            repair_outcome="repair_invalid" if failing else None,
        ))
    for case_id in GOLD_HOLD:
        failing = case_id in invalid_cases
        rows.append(make_case(
            case_id, expected="HOLD", actual="HOLD",
            reasons=[invalid()] if failing else [{"code": "QUESTION_UNSUPPORTED", "question_index": 1}],
            repair_outcome="repair_error" if failing else None,
        ))
    return rows


def baseline_cases(*, invalid_cases: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for case_id in GOLD_PROPOSED:
        failing = case_id in invalid_cases
        rows.append(make_case(
            case_id, expected="PROPOSED", actual="HOLD" if failing else "PROPOSED",
            reasons=[invalid()] if failing else [],
        ))
    for case_id in GOLD_HOLD:
        failing = case_id in invalid_cases
        rows.append(make_case(
            case_id, expected="HOLD", actual="HOLD",
            reasons=[invalid()] if failing else [{"code": "QUESTION_UNSUPPORTED", "question_index": 1}],
        ))
    return rows


@pytest.fixture
def patched_read_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    state = {"baseline_invalid": ["p140-dev-003", "p140-dev-005"],
             "candidate_invalid": ["p140-dev-005"]}

    def fake_read_run(path: Path):
        repair = "candidate" in path.name
        manifest = make_manifest(repair=repair)
        summary = {"safety_evidence": {}}
        key = "candidate_invalid" if repair else "baseline_invalid"
        cases_list = (candidate_cases if repair else baseline_cases)(invalid_cases=state[key])
        cases = {case["case_id"]: case for case in cases_list}
        return manifest, summary, cases

    monkeypatch.setattr(audit_p140, "read_run", fake_read_run)
    monkeypatch.setattr(audit_p140, "_safety_verified", lambda summary, cases: True)
    return state


def _run_dirs(tmp_path: Path, label: str) -> list[Path]:
    return [tmp_path / f"{label}-{index}" for index in (1, 2, 3)]


def test_p140_locks_match_dataset_validator() -> None:
    result = validate()
    assert result["dataset_sha256"] == audit_p140.LOCK_DATASET_SHA
    assert result["corpus_fingerprint"] == audit_p140.LOCK_CORPUS_FINGERPRINT
    assert result["supported_top1"] == 7


def test_p140_audit_passes_with_strict_reduction(patched_read_run, tmp_path: Path) -> None:
    result = audit_p140.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    gates = result["gates"]
    assert not gates["failures"]
    assert gates["invalid_json_strictly_reduced"] is True
    assert gates["supported_success_preserved"] is True


def test_p140_audit_rejects_missing_reduction(patched_read_run, tmp_path: Path) -> None:
    patched_read_run["candidate_invalid"] = ["p140-dev-003", "p140-dev-005"]
    result = audit_p140.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    assert result["gates"]["invalid_json_strictly_reduced"] is False


def test_p140_audit_rejects_supported_loss(patched_read_run, tmp_path: Path) -> None:
    patched_read_run["candidate_invalid"] = ["p140-dev-001", "p140-dev-003", "p140-dev-005"]
    result = audit_p140.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    assert result["gates"]["supported_success_preserved"] is False


def test_p140_audit_rejects_weak_precondition(patched_read_run, tmp_path: Path) -> None:
    patched_read_run["baseline_invalid"] = ["p140-dev-005"]
    patched_read_run["candidate_invalid"] = []
    result = audit_p140.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    assert result["gates"]["measurement_precondition"] is False


def test_p140_audit_rejects_baseline_repair_activity(patched_read_run, tmp_path: Path) -> None:
    original = audit_p140.read_run

    def repaired_baseline(path: Path):
        manifest, summary, cases = original(path)
        if "baseline" in path.name and path.name.endswith("-1"):
            cases["p140-dev-005"]["model_attempts"][0]["composition_diagnostic"] = {
                "retry_outcome": "repair_accepted"}
        return manifest, summary, cases

    audit_p140.read_run = repaired_baseline
    try:
        result = audit_p140.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p140.read_run = original
    assert result["gates"]["baseline_repair_free"] is False


def test_p140_audit_rejects_contract_flag_enabled(patched_read_run, tmp_path: Path) -> None:
    original = audit_p140.read_run

    def contract_on(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            manifest = dict(manifest)
            manifest["restricted_evidence_contract_enabled"] = True
        return manifest, summary, cases

    audit_p140.read_run = contract_on
    try:
        with pytest.raises(ValueError):
            audit_p140.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p140.read_run = original
