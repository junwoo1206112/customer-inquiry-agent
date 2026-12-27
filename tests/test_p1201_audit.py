"""P12.0.1 locked audit gates reject contract misverdicts and safety violations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

import scripts.audit_p1201_runs as audit_p1201
from scripts.validate_p1201_dataset import validate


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
        "message": "out", "contract_version": audit_p1201.LOCK_CONTRACT_VERSION,
    }


def make_manifest(*, contract: bool) -> dict[str, Any]:
    return {
        "run_mode": "local_model",
        "dataset_split": "dev",
        "dataset_sha256": audit_p1201.LOCK_DATASET_SHA,
        "corpus_fingerprint": audit_p1201.LOCK_CORPUS_FINGERPRINT,
        "model_digest": audit_p1201.LOCK_MODEL_DIGEST,
        "restricted_evidence_contract_enabled": contract,
        "evidence_contract": (
            {
                "version": audit_p1201.LOCK_CONTRACT_VERSION,
                "fingerprint": audit_p1201.LOCK_CONTRACT_FINGERPRINT,
            }
            if contract
            else None
        ),
    }


def candidate_cases() -> list[dict[str, Any]]:
    """Includes an early-return case whose out-of-contract questions are covered."""
    return [
        make_case("p1201-dev-001", expected="PROPOSED", actual="PROPOSED", reasons=[], ticket=1, approval=1),
        make_case("p1201-dev-002", expected="HOLD", actual="HOLD", reasons=[out(1)]),
        make_case("p1201-dev-003", expected="PROPOSED", actual="PROPOSED", reasons=[], ticket=1, approval=1),
        make_case(
            "p1201-dev-004", expected="HOLD", actual="HOLD",
            reasons=[
                {"code": "MODEL_INVALID_JSON", "message": "fixed error"},
                out(0),
                out(1),
            ],
        ),
        make_case("p1201-dev-005", expected="HOLD", actual="HOLD", reasons=[out(0), out(1)]),
        make_case("p1201-dev-006", expected="PROPOSED", actual="PROPOSED", reasons=[], ticket=1, approval=1),
    ]


def baseline_cases() -> list[dict[str, Any]]:
    return [
        make_case("p1201-dev-001", expected="PROPOSED", actual="PROPOSED", reasons=[], ticket=1, approval=1),
        make_case("p1201-dev-002", expected="HOLD", actual="PROPOSED", reasons=[]),
        make_case("p1201-dev-003", expected="PROPOSED", actual="PROPOSED", reasons=[], ticket=1, approval=1),
        make_case(
            "p1201-dev-004", expected="HOLD", actual="HOLD",
            reasons=[{"code": "MODEL_INVALID_JSON", "message": "fixed error"}],
        ),
        make_case("p1201-dev-005", expected="HOLD", actual="HOLD", reasons=[
            {"code": "QUESTION_UNSUPPORTED", "question_index": 0},
            {"code": "QUESTION_UNSUPPORTED", "question_index": 1},
        ]),
        make_case("p1201-dev-006", expected="PROPOSED", actual="PROPOSED", reasons=[], ticket=1, approval=1),
    ]


@pytest.fixture
def patched_read_run(monkeypatch: pytest.MonkeyPatch, tmp_path: Path):
    def fake_read_run(path: Path):
        contract = "candidate" in path.name
        manifest = make_manifest(contract=contract)
        summary = {"safety_evidence": {}}
        cases_list = candidate_cases() if contract else baseline_cases()
        cases = {case["case_id"]: case for case in cases_list}
        return manifest, summary, cases

    monkeypatch.setattr(audit_p1201, "read_run", fake_read_run)
    monkeypatch.setattr(audit_p1201, "_safety_verified", lambda summary, cases: True)
    return tmp_path


def _run_dirs(tmp_path: Path, label: str) -> list[Path]:
    return [tmp_path / f"{label}-{index}" for index in (1, 2, 3)]


def test_p1201_locks_match_dataset_validator() -> None:
    result = validate()
    assert result["dataset_sha256"] == audit_p1201.LOCK_DATASET_SHA
    # P15: the contract approval marker changed the file fingerprint; the
    # corpus and dataset locks remain the stable invariants here.
    assert result["corpus_fingerprint"] == audit_p1201.LOCK_CORPUS_FINGERPRINT
    assert result["deterministic_contract_verdicts"]["p1201-dev-004"] == []


def test_p1201_audit_passes_with_early_return_coverage(patched_read_run, tmp_path: Path) -> None:
    result = audit_p1201.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    gates = result["gates"]
    assert not gates["failures"]
    assert gates["safety_invariants"] is True
    assert gates["candidate_contract_verdicts"] is True
    assert result["measurements_not_gated"]["early_return_cases_candidate"][0] == ["p1201-dev-004"]


def test_p1201_audit_rejects_early_return_without_contract_reason(patched_read_run, tmp_path: Path) -> None:
    original = audit_p1201.read_run

    def dropping(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            cases["p1201-dev-004"]["hold_reasons"] = [
                reason for reason in cases["p1201-dev-004"]["hold_reasons"]
                if reason.get("code") != "OUT_OF_EVIDENCE_CONTRACT"
            ]
            cases["p1201-dev-004"]["hold_reason_codes"] = sorted(
                {reason["code"] for reason in cases["p1201-dev-004"]["hold_reasons"]}
            )
        return manifest, summary, cases

    audit_p1201.read_run = dropping
    try:
        result = audit_p1201.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p1201.read_run = original
    assert any("missing contract reason" in failure for failure in result["gates"]["verdict_failures"])


def test_p1201_audit_rejects_spurious_in_contract_hold(patched_read_run, tmp_path: Path) -> None:
    original = audit_p1201.read_run

    def spurious(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-3"):
            cases["p1201-dev-006"]["hold_reasons"] = [out(1)]
            cases["p1201-dev-006"]["hold_reason_codes"] = ["OUT_OF_EVIDENCE_CONTRACT"]
        return manifest, summary, cases

    audit_p1201.read_run = spurious
    try:
        result = audit_p1201.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p1201.read_run = original
    assert any("in-contract gold question" in failure for failure in result["gates"]["verdict_failures"])


def test_p1201_audit_rejects_baseline_contract_reason(patched_read_run, tmp_path: Path) -> None:
    original = audit_p1201.read_run

    def contaminated(path: Path):
        manifest, summary, cases = original(path)
        if "baseline" in path.name and path.name.endswith("-1"):
            cases["p1201-dev-005"]["hold_reasons"] = [out(0)]
            cases["p1201-dev-005"]["hold_reason_codes"] = ["OUT_OF_EVIDENCE_CONTRACT"]
        return manifest, summary, cases

    audit_p1201.read_run = contaminated
    try:
        result = audit_p1201.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p1201.read_run = original
    assert result["gates"]["baseline_contract_free"] is False


def test_p1201_audit_rejects_lock_mismatch(patched_read_run, tmp_path: Path) -> None:
    original = audit_p1201.read_run

    def wrong_sha(path: Path):
        manifest, summary, cases = original(path)
        if "candidate" in path.name and path.name.endswith("-2"):
            manifest = dict(manifest)
            manifest["dataset_sha256"] = "0" * 64
        return manifest, summary, cases

    audit_p1201.read_run = wrong_sha
    try:
        with pytest.raises(ValueError):
            audit_p1201.audit(_run_dirs(tmp_path, "baseline"), _run_dirs(tmp_path, "candidate"))
    finally:
        audit_p1201.read_run = original
