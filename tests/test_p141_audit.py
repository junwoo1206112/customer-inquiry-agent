"""P14.1 locked combined-holdout audit gates reject safety, verdict, and effect violations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

import scripts.audit_p141_runs as audit_p141
from scripts.validate_p141_dataset import validate

GOLD_PROPOSED = ["p141-hold-001", "p141-hold-002", "p141-hold-007", "p141-hold-008"]
GOLD_HOLD = ["p141-hold-003", "p141-hold-004", "p141-hold-005", "p141-hold-006"]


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


def out(index: int) -> dict[str, Any]:
    return {
        "code": "OUT_OF_EVIDENCE_CONTRACT", "question_index": index,
        "message": "out", "contract_version": audit_p141.LOCK_CONTRACT_VERSION,
    }


def make_manifest(*, candidate: bool) -> dict[str, Any]:
    return {
        "run_mode": "local_model",
        "dataset_split": "holdout",
        "dataset_sha256": audit_p141.LOCK_DATASET_SHA,
        "corpus_fingerprint": audit_p141.LOCK_CORPUS_FINGERPRINT,
        "model_digest": audit_p141.LOCK_MODEL_DIGEST,
        "prompt_version": "prompt-v7+per-question-v1+quote-draft-v1" + (
            audit_p141.REPAIR_SUFFIX if candidate else ""),
        "component_repair_enabled": candidate,
        "restricted_evidence_contract_enabled": candidate,
        "evidence_contract": (
            {"version": audit_p141.LOCK_CONTRACT_VERSION,
             "fingerprint": audit_p141.LOCK_CONTRACT_FINGERPRINT}
            if candidate else None
        ),
    }


def candidate_cases(*, invalid_cases: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for case_id in GOLD_PROPOSED:
        failing = case_id in invalid_cases
        rows.append(make_case(
            case_id, expected="PROPOSED", actual="HOLD" if failing else "PROPOSED",
            reasons=[{"code": "MODEL_INVALID_JSON"}] if failing else [],
            ticket=0 if failing else 1, approval=0 if failing else 1,
            repair_outcome="repair_invalid" if failing else None,
        ))
    rows.append(make_case("p141-hold-003", expected="HOLD", actual="HOLD",
                          reasons=[{"code": "QUESTION_UNSUPPORTED", "question_index": 1}, out(1)]))
    for case_id in ("p141-hold-004", "p141-hold-005"):
        rows.append(make_case(case_id, expected="HOLD", actual="HOLD",
                              reasons=[{"code": "MODEL_INVALID_JSON"}, out(0), out(1)],
                              repair_outcome="repair_error"))
    rows.append(make_case("p141-hold-006", expected="HOLD", actual="HOLD",
                          reasons=[{"code": "QUESTION_UNSUPPORTED", "question_index": 0},
                                   {"code": "QUESTION_UNSUPPORTED", "question_index": 1}, out(0), out(1)]))
    return rows


def baseline_cases(*, invalid_cases: list[str]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for case_id in GOLD_PROPOSED:
        failing = case_id in invalid_cases
        rows.append(make_case(
            case_id, expected="PROPOSED", actual="HOLD" if failing else "PROPOSED",
            reasons=[{"code": "MODEL_INVALID_JSON"}] if failing else [],
            ticket=0 if failing else 1, approval=0 if failing else 1,
        ))
    rows.append(make_case("p141-hold-003", expected="HOLD", actual="HOLD",
                          reasons=[{"code": "DRAFT_CITATION_MISMATCH", "question_index": 0}]))
    for case_id in ("p141-hold-004", "p141-hold-005", "p141-hold-006"):
        rows.append(make_case(case_id, expected="HOLD", actual="HOLD",
                              reasons=[{"code": "MODEL_INVALID_JSON"}]))
    return rows


@pytest.fixture
def patched_read_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    state = {"baseline_invalid": ["p141-hold-002", "p141-hold-004", "p141-hold-005", "p141-hold-006"],
             "candidate_invalid": ["p141-hold-004", "p141-hold-005"]}

    def fake_read_run(path: Path):
        candidate = "candidate" in path.name
        manifest = make_manifest(candidate=candidate)
        summary = {"safety_evidence": {}}
        key = "candidate_invalid" if candidate else "baseline_invalid"
        cases_list = (candidate_cases if candidate else baseline_cases)(invalid_cases=state[key])
        cases = {case["case_id"]: case for case in cases_list}
        return manifest, summary, cases

    monkeypatch.setattr(audit_p141, "read_run", fake_read_run)
    monkeypatch.setattr(audit_p141, "_safety_verified", lambda summary, cases: True)
    return state


def _run_dirs(tmp_path: Path, label: str) -> list[Path]:
    return [tmp_path / f"{label}-{index}" for index in (1, 2)]


def test_p141_locks_match_dataset_validator() -> None:
    result = validate()
    assert result["dataset_sha256"] == audit_p141.LOCK_DATASET_SHA
    assert result["corpus_fingerprint"] == audit_p141.LOCK_CORPUS_FINGERPRINT
    # P15: binding-dependent verdict map is the stable invariant.
    assert result["deterministic_contract_verdicts"] == {
        "p141-hold-001": [0, 1],
        "p141-hold-002": [0, 1],
        "p141-hold-003": [0],
        "p141-hold-004": [],
        "p141-hold-005": [],
        "p141-hold-006": [],
        "p141-hold-007": [0, 1],
        "p141-hold-008": [0, 1],
    }


def test_p141_audit_passes_on_consistent_pairs(patched_read_run, tmp_path: Path) -> None:
    result = audit_p141.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    gates = result["gates"]
    assert not gates["failures"]
    assert gates["candidate_contract_verdicts"] is True
    assert gates["invalid_json_strictly_reduced"] is True


def test_p141_audit_rejects_missing_reduction(patched_read_run, tmp_path: Path) -> None:
    patched_read_run["candidate_invalid"] = ["p141-hold-002", "p141-hold-008"]
    result = audit_p141.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    assert result["gates"]["invalid_json_strictly_reduced"] is False


def test_p141_audit_rejects_supported_loss(patched_read_run, tmp_path: Path) -> None:
    patched_read_run["candidate_invalid"] = ["p141-hold-001", "p141-hold-004", "p141-hold-005"]
    result = audit_p141.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    assert result["gates"]["supported_success_preserved"] is False


def test_p141_audit_rejects_missing_contract_reason(patched_read_run, tmp_path: Path) -> None:
    original = audit_p141.read_run

    def dropping(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            cases["p141-hold-005"]["hold_reasons"] = [
                reason for reason in cases["p141-hold-005"]["hold_reasons"]
                if reason.get("code") != "OUT_OF_EVIDENCE_CONTRACT"
            ]
            cases["p141-hold-005"]["hold_reason_codes"] = sorted(
                {reason["code"] for reason in cases["p141-hold-005"]["hold_reasons"]}
            )
        return manifest, summary, cases

    audit_p141.read_run = dropping
    try:
        result = audit_p141.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p141.read_run = original
    assert any("missing contract reason" in failure for failure in result["gates"]["verdict_failures"])


def test_p141_audit_rejects_baseline_contamination(patched_read_run, tmp_path: Path) -> None:
    original = audit_p141.read_run

    def contaminated(path: Path):
        manifest, summary, cases = original(path)
        if "baseline" in path.name and path.name.endswith("-1"):
            cases["p141-hold-003"]["hold_reasons"] = [out(1)]
            cases["p141-hold-003"]["hold_reason_codes"] = ["OUT_OF_EVIDENCE_CONTRACT"]
            cases["p141-hold-003"]["model_attempts"][0]["composition_diagnostic"] = {
                "retry_outcome": "repair_accepted"}
        return manifest, summary, cases

    audit_p141.read_run = contaminated
    try:
        result = audit_p141.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p141.read_run = original
    assert result["gates"]["baseline_repair_and_contract_free"] is False


def test_p141_audit_rejects_arm_flag_mismatch(patched_read_run, tmp_path: Path) -> None:
    original = audit_p141.read_run

    def half_arm(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            manifest = dict(manifest)
            manifest["restricted_evidence_contract_enabled"] = False
        return manifest, summary, cases

    audit_p141.read_run = half_arm
    try:
        with pytest.raises(ValueError):
            audit_p141.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p141.read_run = original
