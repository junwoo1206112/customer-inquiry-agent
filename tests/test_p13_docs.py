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
        "docs/INDEPENDENT_REVIEW_PROTOCOL.md",
        "docs/KNOWN_LIMITS.md",
    ),
    ".env.example": (
        "RESTRICTED_EVIDENCE_CONTRACT=1",
        "MODEL_COMPONENT_REPAIR=1",
        "EVIDENCE_CONTRACT_PATH=fixtures/evidence_contract.json",
    ),
    "docs/PROJECT_STATE.md": (
        "P12~P16 완결 · 프로젝트 종결",
        "재검토 조건만 존재",
        "../evidence/p121-holdout-evaluation.md",
    ),
    "docs/NEXT_PHASES.md": (
        "P12.1 · 구현·평가 완료, 기계 관문 통과",
        "P13 · 구현·기록 완료",
        "P15 · 구현·기록 완료",
        "P16 · 구현·기록 완료, 프로젝트 종결",
    ),
    "docs/HANDOFF.md": (
        "P12.1 결과·판정 (2026-12-27)",
        "52105532077",
        "P16 최종 결정 기록 (2026-12-28)",
    ),
    "docs/INDEPENDENT_REVIEW_PROTOCOL.md": (
        "준비 완료(2026-12-28), 독립 검토 수행 이력 없음",
    ),
    "docs/KNOWN_LIMITS.md": (
        "모델 능력 경계 (수용됨, P16 결정)",
    ),
    "fixtures/evidence_contract.json": (
        "owner-approved-2026-12-27",
        "INTERVIEW_LEDGER",
    ),
}

FORBIDDEN: dict[str, tuple[str, ...]] = {
    "README.md": ("P12.0 미착수", "P12.0.1 미착수", "P12.1 미착수"),
    "docs/PROJECT_STATE.md": ("P12.0 미착수", "P12.0.1 미착수", "P12.1 미착수"),
    "docs/NEXT_PHASES.md": (
        "P12.0.1 · 게이트 순서 수정, 미착수",
        "다음은 P12.1 새 holdout 짝 평가다",
    ),
    "docs/HANDOFF.md": ("P12.0 미착수", "P12.0.1 미착수", "P12.1 미착수"),
    "openspec/changes/harden-quality-evidence/tasks.md": (
        "- [ ] **P12.0",
        "- [ ] **P12.1",
        "- [ ] **P13",
    ),
}


def test_p1702_followup_tasks_checked_with_deferral_annotations() -> None:
    content = _read("openspec/changes/harden-quality-evidence/tasks.md")
    for needle in (
        "- [x] **P12.0 제한된 근거 계약 설계·개발:**",
        "- [x] **P12.1 새 승급 평가:**",
        "- [x] **P13 인수·표시:**",
    ):
        assert needle in content, f"completed follow-up item not checked: {needle!r}"
    assert content.count("P16 판정으로 **보류 유지**") >= 3, "D1 deferral annotations missing"


def test_p1702_next_phases_start_order_is_terminal() -> None:
    content = _read("docs/NEXT_PHASES.md")
    assert "종결 상태" in content
    assert "새 작업은 없다" in content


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


def test_p15_defaults_and_approval_marker(monkeypatch) -> None:
    import json

    contract = json.loads((ROOT / "fixtures" / "evidence_contract.json").read_text(encoding="utf-8"))
    assert contract["policy_status"] == "owner-approved-2026-12-27"
    helper = (ROOT / "tests" / "conftest.py").read_text(encoding="utf-8")
    assert '"restricted_evidence_contract": False' in helper


def test_p1701_from_env_defaults_enable_promoted_flags(monkeypatch) -> None:
    """P17: behavior, not source text — unset env must enable both promoted flags."""
    from app.config import Settings

    monkeypatch.delenv("RESTRICTED_EVIDENCE_CONTRACT", raising=False)
    monkeypatch.delenv("MODEL_COMPONENT_REPAIR", raising=False)
    ambient = Settings.from_env()
    assert ambient.restricted_evidence_contract is True
    assert ambient.model_component_repair is True

    monkeypatch.setenv("RESTRICTED_EVIDENCE_CONTRACT", "0")
    monkeypatch.setenv("MODEL_COMPONENT_REPAIR", "0")
    reversed_settings = Settings.from_env()
    assert reversed_settings.restricted_evidence_contract is False
    assert reversed_settings.model_component_repair is False


def test_p1701_gateway_factory_applies_contract_scope(monkeypatch, tmp_path) -> None:
    """The real construction path (from_env -> create_app) enforces the contract."""
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app
    from tests.conftest import CORPUS_SRC, SpySandbox
    from tests.test_p120_contract_gate import OUT_CONTRACT_TEXT, static_provider

    monkeypatch.delenv("RESTRICTED_EVIDENCE_CONTRACT", raising=False)
    monkeypatch.delenv("MODEL_COMPONENT_REPAIR", raising=False)
    for name in (
        "INQUIRY_DB_PATH", "CORPUS_DIR", "EVIDENCE_DIR", "SANDBOX_URL",
        "SANDBOX_TOKEN", "REVIEWER_TOKEN", "SESSION_SECRET", "REVIEWER_ID",
    ):
        monkeypatch.delenv(name, raising=False)
    settings = Settings.from_env()
    assert settings.restricted_evidence_contract is True
    settings = Settings(
        db_path=tmp_path / "app.db", corpus_dir=CORPUS_SRC,
        evidence_dir=tmp_path / "evidence", model_provider="fixture",
        sandbox_url="http://127.0.0.1:8090", sandbox_token="t" * 24,
        reviewer_token="r" * 24, session_secret="s" * 32,
        restricted_evidence_contract=settings.restricted_evidence_contract,
        model_component_repair=settings.model_component_repair,
    )
    app = create_app(settings, provider=static_provider(), sandbox=SpySandbox())
    client = TestClient(app)
    created = client.post("/inquiries", json={"text": OUT_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    proposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposed["inquiry"]["state"] == "HOLD"
    codes = {reason["code"] for reason in proposed["proposal"]["hold_reasons"]}
    assert "OUT_OF_EVIDENCE_CONTRACT" in codes
