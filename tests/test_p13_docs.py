"""P13 documentation consistency: representative numbers, links, and stale phrasing."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


REQUIRED: dict[str, tuple[str, ...]] = {
    "README.md": (
        "evidence/p121-holdout-evaluation.md",
        "P12.1 제한 근거 계약 holdout(짝 반복 2회)",
        "RESTRICTED_EVIDENCE_CONTRACT",
        "evidence/p13-representation-alignment.md",
        "evidence/p140-repair-evaluation.md",
        "evidence/p141-combined-evaluation.md",
        "P14.2부터 기본값이 on",
    ),
    ".env.example": (
        "RESTRICTED_EVIDENCE_CONTRACT=1",
        "MODEL_COMPONENT_REPAIR=1",
        "EVIDENCE_CONTRACT_PATH=fixtures/evidence_contract.json",
    ),
    "docs/PROJECT_STATE.md": (
        "P12·P13·P14·P15 라인 완결 (계약·수리 기본 on)",
        "남은 사람 결정 세 가지",
        "../evidence/p121-holdout-evaluation.md",
    ),
    "docs/NEXT_PHASES.md": (
        "P12.1 · 구현·평가 완료, 기계 관문 통과",
        "P13 · 구현·기록 완료",
        "P15 · 구현·기록 완료",
    ),
    "docs/HANDOFF.md": (
        "P12.1 결과·판정 (2026-12-27)",
        "52105532077",
    ),
    "fixtures/evidence_contract.json": (
        "owner-approved-2026-12-27",
        "INTERVIEW_LEDGER",
    ),
}

FORBIDDEN: dict[str, tuple[str, ...]] = {
    "README.md": ("P12.0 미착수", "P12.0.1 미착수", "P12.1 미착수"),
    "docs/PROJECT_STATE.md": ("P12.0 미착수", "P12.0.1 미착수", "P12.1 미착수"),
    "docs/NEXT_PHASES.md": ("P12.0.1 · 게이트 순서 수정, 미착수",),
    "docs/HANDOFF.md": ("P12.0 미착수", "P12.0.1 미착수", "P12.1 미착수"),
}


def test_p13_docs_contain_current_state_and_links() -> None:
    for path, needles in REQUIRED.items():
        content = _read(path)
        for needle in needles:
            assert needle in content, f"{path}: missing current-state string: {needle!r}"


def test_p13_docs_avoid_stale_not_started_phrasing() -> None:
    for path, needles in FORBIDDEN.items():
        content = _read(path)
        for needle in needles:
            assert needle not in content, f"{path}: stale phrasing present: {needle!r}"


def test_p13_verdict_files_exist() -> None:
    for path in (
        "evidence/p120-restricted-evidence-evaluation.md",
        "evidence/p1201-gate-order-evaluation.md",
        "evidence/p121-holdout-evaluation.md",
        "evidence/p121-audit.json",
        "evidence/p121-preregistration.md",
        "fixtures/evidence_contract.json",
    ):
        assert (ROOT / path).is_file(), f"missing verdict artifact: {path}"


def test_p15_defaults_and_approval_marker() -> None:
    import inspect
    import json

    contract = json.loads((ROOT / "fixtures" / "evidence_contract.json").read_text(encoding="utf-8"))
    assert contract["policy_status"] == "owner-approved-2026-12-27"
    source = inspect.getsource(__import__("app.config", fromlist=["Settings"]).Settings)
    assert "restricted_evidence_contract: bool = True" in source
    assert "model_component_repair: bool = True" in source
    helper = (ROOT / "tests" / "conftest.py").read_text(encoding="utf-8")
    assert '"restricted_evidence_contract": False' in helper
