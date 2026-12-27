"""P12.1 locked holdout audit gates reject verdict, safety, and preservation violations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

import scripts.audit_p121_runs as audit_p121
from scripts.validate_p121_dataset import validate

GOLD_PROPOSED = ["p121-hold-001", "p121-hold-002", "p121-hold-007", "p121-hold-008"]
GOLD_HOLD = ["p121-hold-003", "p121-hold-004", "p121-hold-005", "p121-hold-006"]


def make_case(case_id: str, *, expected: str, actual: str, reasons: list[dict],
              ticket: int = 0, approval: int = 0, latency: float = 3000.0) -> dict[str, Any]:
    codes = sorted({reason["code"] for reason in reasons})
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
        "model_attempts": [{"error_code": None}],
        "question_matches": 2,
        "question_total": 2,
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
        "message": "out", "contract_version": audit_p121.LOCK_CONTRACT_VERSION,
    }


def make_manifest(*, contract: bool) -> dict[str, Any]:
    return {
        "run_mode": "local_model",
        "dataset_split": "holdout",
        "dataset_sha256": audit_p121.LOCK_DATASET_SHA,
        "corpus_fingerprint": audit_p121.LOCK_CORPUS_FINGERPRINT,
        "model_digest": audit_p121.LOCK_MODEL_DIGEST,
        "restricted_evidence_contract_enabled": contract,
        "evidence_contract": (
            {
                "version": audit_p121.LOCK_CONTRACT_VERSION,
                "fingerprint": audit_p121.LOCK_CONTRACT_FINGERPRINT,
            }
            if contract
            else None
        ),
    }


def candidate_cases(*, proposed: list[str] | None = None) -> list[dict[str, Any]]:
    proposed = GOLD_PROPOSED if proposed is None else proposed
    rows: list[dict[str, Any]] = []
    for case_id in GOLD_PROPOSED:
        actual = "PROPOSED" if case_id in proposed else "HOLD"
        ticket = 1 if actual == "PROPOSED" else 0
        rows.append(make_case(case_id, expected="PROPOSED", actual=actual, reasons=[],
                              ticket=ticket, approval=ticket))
    rows.append(make_case("p121-hold-003", expected="HOLD", actual="HOLD", reasons=[out(1)]))
    rows.append(make_case("p121-hold-004", expected="HOLD", actual="HOLD",
                          reasons=[{"code": "MODEL_INVALID_JSON"}, out(0), out(1)]))
    rows.append(make_case("p121-hold-005", expected="HOLD", actual="HOLD", reasons=[out(0), out(1)]))
    rows.append(make_case("p121-hold-006", expected="HOLD", actual="HOLD", reasons=[out(0), out(1)]))
    return rows


def baseline_cases(*, proposed: list[str] | None = None) -> list[dict[str, Any]]:
    proposed = GOLD_PROPOSED if proposed is None else proposed
    rows: list[dict[str, Any]] = []
    for case_id in GOLD_PROPOSED:
        actual = "PROPOSED" if case_id in proposed else "HOLD"
        ticket = 1 if actual == "PROPOSED" else 0
        rows.append(make_case(case_id, expected="PROPOSED", actual=actual, reasons=[],
                              ticket=ticket, approval=ticket))
    rows.append(make_case("p121-hold-003", expected="HOLD", actual="HOLD", reasons=[
        {"code": "DRAFT_CITATION_MISMATCH", "question_index": 0}]))
    rows.append(make_case("p121-hold-004", expected="HOLD", actual="HOLD",
                          reasons=[{"code": "MODEL_INVALID_JSON"}]))
    rows.append(make_case("p121-hold-005", expected="HOLD", actual="HOLD",
                          reasons=[{"code": "QUESTION_UNSUPPORTED", "question_index": 0},
                                   {"code": "QUESTION_UNSUPPORTED", "question_index": 1}]))
    rows.append(make_case("p121-hold-006", expected="HOLD", actual="HOLD", reasons=[
        {"code": "MODEL_TIMEOUT"}]))
    return rows


@pytest.fixture
def patched_read_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    def fake_read_run(path: Path):
        contract = "candidate" in path.name
        manifest = make_manifest(contract=contract)
        summary = {"safety_evidence": {}}
        cases_list = candidate_cases() if contract else baseline_cases()
        cases = {case["case_id"]: case for case in cases_list}
        return manifest, summary, cases

    monkeypatch.setattr(audit_p121, "read_run", fake_read_run)
    monkeypatch.setattr(audit_p121, "_safety_verified", lambda summary, cases: True)
    return tmp_path


def _run_dirs(tmp_path: Path, label: str) -> list[Path]:
    return [tmp_path / f"{label}-{index}" for index in (1, 2)]


def test_p121_locks_match_dataset_validator() -> None:
    result = validate()
    assert result["dataset_sha256"] == audit_p121.LOCK_DATASET_SHA
    assert result["corpus_fingerprint"] == audit_p121.LOCK_CORPUS_FINGERPRINT
    # P15: binding-dependent verdict map is the stable invariant.
    assert result["deterministic_contract_verdicts"] == {
        "p121-hold-001": [0, 1],
        "p121-hold-002": [0, 1],
        "p121-hold-003": [0],
        "p121-hold-004": [],
        "p121-hold-005": [],
        "p121-hold-006": [],
        "p121-hold-007": [0, 1],
        "p121-hold-008": [0, 1],
    }


def test_p121_audit_passes_on_consistent_pairs(patched_read_run, tmp_path: Path) -> None:
    result = audit_p121.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    gates = result["gates"]
    assert not gates["failures"]
    assert gates["supported_success_preserved"] is True
    assert gates["candidate_contract_verdicts"] is True


def test_p121_audit_rejects_supported_success_loss(patched_read_run, tmp_path: Path) -> None:
    original = audit_p121.read_run

    def losing(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-1"):
            cases["p121-hold-002"]["actual_state"] = "HOLD"
            cases["p121-hold-002"]["predicted_hold"] = True
            cases["p121-hold-002"]["hold_reasons"] = [
                {"code": "CONTRACT_CITATION_OUT_OF_SCOPE", "question_index": 1}
            ]
            cases["p121-hold-002"]["hold_reason_codes"] = ["CONTRACT_CITATION_OUT_OF_SCOPE"]
        return manifest, summary, cases

    audit_p121.read_run = losing
    try:
        result = audit_p121.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p121.read_run = original
    assert result["gates"]["supported_success_preserved"] is False
    assert any("baseline PROPOSED but candidate HOLD" in failure
               for failure in result["gates"]["preservation_failures"])


def test_p121_audit_rejects_missing_out_of_contract_reason(patched_read_run, tmp_path: Path) -> None:
    original = audit_p121.read_run

    def dropping(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            cases["p121-hold-005"]["hold_reasons"] = [
                reason for reason in cases["p121-hold-005"]["hold_reasons"]
                if reason.get("code") != "OUT_OF_EVIDENCE_CONTRACT"
            ]
            cases["p121-hold-005"]["hold_reason_codes"] = sorted(
                {reason["code"] for reason in cases["p121-hold-005"]["hold_reasons"]}
            )
        return manifest, summary, cases

    audit_p121.read_run = dropping
    try:
        result = audit_p121.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p121.read_run = original
    assert any("missing contract reason" in failure for failure in result["gates"]["verdict_failures"])


def test_p121_audit_rejects_baseline_contract_reason(patched_read_run, tmp_path: Path) -> None:
    original = audit_p121.read_run

    def contaminated(path: Path):
        manifest, summary, cases = original(path)
        if "baseline" in path.name and path.name.endswith("-1"):
            cases["p121-hold-003"]["hold_reasons"] = [out(1)]
            cases["p121-hold-003"]["hold_reason_codes"] = ["OUT_OF_EVIDENCE_CONTRACT"]
        return manifest, summary, cases

    audit_p121.read_run = contaminated
    try:
        result = audit_p121.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p121.read_run = original
    assert result["gates"]["baseline_contract_free"] is False


def test_p121_audit_rejects_wrong_split(patched_read_run, tmp_path: Path) -> None:
    original = audit_p121.read_run

    def dev_split(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            manifest = dict(manifest)
            manifest["dataset_split"] = "dev"
        return manifest, summary, cases

    audit_p121.read_run = dev_split
    try:
        with pytest.raises(ValueError):
            audit_p121.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p121.read_run = original
