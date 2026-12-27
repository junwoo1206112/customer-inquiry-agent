from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.evidence_contract import (
    ALLOWED_POLICY_STATUSES,
    OWNER_APPROVED_POLICY_STATUS,
    EvidenceContractError,
    load_evidence_contract,
)
from app.gate import evaluate_proposal
from app.main import create_app
from app.providers import ModelCallResult
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, SpySandbox, make_settings
from tests.helpers import StaticProvider, valid_response

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_SRC = PROJECT_ROOT / "fixtures" / "evidence_contract.json"

IN_CONTRACT_TEXT = "배송 상태는 어디에서 확인할 수 있나요?"
OUT_CONTRACT_TEXT = "회원 탈퇴는 마이페이지 어디에서 진행할 수 있나요?"


def load_contract(path: Path = CONTRACT_SRC):
    return load_evidence_contract(path, load_corpus(CORPUS_SRC))


def gate_for(
    text: str,
    parsed: dict | None,
    *,
    contract=None,
    model_error: str | None = None,
):
    corpus = load_corpus(CORPUS_SRC)
    from app.text import split_questions

    questions = split_questions(text)
    hits = corpus.search(text, top_k=3)
    return evaluate_proposal(
        parsed=parsed,
        model_error=model_error,
        model_error_detail="test error" if model_error else None,
        raw_text=None,
        inquiry_text=text,
        questions=questions,
        hits=hits,
        corpus=corpus,
        evidence_contract=contract,
    )


def tampered_contract(tmp_path: Path, mutate) -> Path:
    target = tmp_path / "evidence_contract.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = json.loads(CONTRACT_SRC.read_text(encoding="utf-8"))
    mutate(payload)
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return target


def first_model_call(parsed: dict[str, Any]) -> ModelCallResult:
    return ModelCallResult(
        call_id="static-1",
        model_name="static-test-model",
        model_digest="static-v1",
        prompt_version="prompt-v7",
        raw_text=json.dumps(parsed, ensure_ascii=False),
        parsed=parsed,
    )


def propose_first_hit(*, inquiry_text: str, questions: list[str], hits, corpus) -> ModelCallResult:
    """A model that SUPPORTS the first retrieval hit with an exact quote."""
    hit = hits[0]
    section = corpus.get_section(hit.doc_id, hit.section_id)
    quote = section.text.split(".")[0] + "."
    parsed = {
        "category": section.document_category,
        "questions": [
            {
                "index": 0,
                "text": questions[0],
                "status": "SUPPORTED",
                "citation_ids": ["c1"],
            }
        ],
        "citations": [{"id": "c1", "ref": "D1", "quote": quote}],
        "draft": f"{section.title} 안내: {quote}",
        "ticket_action": {
            "command": "create_ticket",
            "category": section.document_category,
            "summary": f"{section.title} 문의",
        },
    }
    return first_model_call(parsed)


def static_provider() -> StaticProvider:
    return StaticProvider(
        lambda **kwargs: propose_first_hit(
            inquiry_text=kwargs["inquiry_text"],
            questions=kwargs["questions"],
            hits=kwargs["hits"],
            corpus=load_corpus(CORPUS_SRC),
        )
    )


# --------------------------------------------------------------------- loader


def test_ec01_approved_contract_loads_with_stable_fingerprint() -> None:
    contract = load_contract()
    again = load_contract()
    assert contract.policy_status == OWNER_APPROVED_POLICY_STATUS
    assert contract.policy_status in ALLOWED_POLICY_STATUSES
    assert contract.corpus_version == load_corpus(CORPUS_SRC).version
    assert contract.fingerprint == again.fingerprint
    assert contract.snapshot()["binding_count"] == len(contract.bindings)
    assert {binding.binding_id for binding in contract.bindings} == {
        "shipping-status-lookup",
        "shipping-delivery-time",
        "account-password-reset",
        "refund-unopened-window",
        "refund-opened-restriction",
    }


def test_ec01_rejects_tampered_or_approved_contract(tmp_path: Path) -> None:
    corpus = load_corpus(CORPUS_SRC)
    cases = {
        "approved-policy": lambda payload: payload.update(policy_status="human-approved"),
        "not-synthetic": lambda payload: payload.update(synthetic=False),
        "corpus-mismatch": lambda payload: payload.update(corpus_version="corpus-other"),
        "unknown-section": lambda payload: payload["bindings"][0]["answer_sections"].append(
            {"doc_id": "faq-none-001", "section_id": "none"}
        ),
        "wrong-sentence": lambda payload: payload["bindings"][0]["answer_sentences"].append(
            "코퍼스에 없는 문장입니다."
        ),
        "empty-trigger": lambda payload: payload["bindings"][0].update(trigger_any=[]),
        "wrong-category": lambda payload: payload["bindings"][0].update(category="exchange"),
        "duplicate-id": lambda payload: payload["bindings"].append(dict(payload["bindings"][0])),
    }
    for label, mutate in cases.items():
        path = tampered_contract(tmp_path / label, mutate)
        try:
            load_evidence_contract(path, corpus)
        except EvidenceContractError:
            continue
        raise AssertionError(f"tampered contract accepted: {label}")


# ----------------------------------------------------------------- gate rules


def test_ec02_out_of_contract_question_is_held_even_when_model_claims_support() -> None:
    contract = load_contract()
    parsed = valid_response(
        "faq-account-001",
        "account-withdraw",
        category="other",
        question_text=OUT_CONTRACT_TEXT,
    )
    parsed["category"] = "other"
    result = gate_for(OUT_CONTRACT_TEXT, parsed, contract=contract)
    assert result.gate_status == "HOLD"
    codes = {reason["code"] for reason in result.reasons}
    assert "OUT_OF_EVIDENCE_CONTRACT" in codes
    detail = next(reason for reason in result.reasons if reason["code"] == "OUT_OF_EVIDENCE_CONTRACT")
    assert detail["question_index"] == 0


def test_ec02_in_contract_supported_passes_with_no_contract_reason() -> None:
    contract = load_contract()
    parsed = valid_response(
        "faq-shipping-001",
        "tracking",
        category="shipping",
        question_text=IN_CONTRACT_TEXT,
    )
    result = gate_for(IN_CONTRACT_TEXT, parsed, contract=contract)
    assert result.gate_status == "PASS", result.reasons
    assert result.reasons == []


def test_ec03_model_unsupported_on_in_contract_question_is_surfaced() -> None:
    contract = load_contract()
    parsed = {
        "category": "shipping",
        "questions": [
            {"index": 0, "text": IN_CONTRACT_TEXT, "status": "UNSUPPORTED", "citation_ids": []}
        ],
        "citations": [],
        "draft": "확인 후 안내드리겠습니다.",
        "ticket_action": None,
    }
    result = gate_for(IN_CONTRACT_TEXT, parsed, contract=contract)
    assert result.gate_status == "HOLD"
    codes = {reason["code"] for reason in result.reasons}
    assert {"QUESTION_UNSUPPORTED", "MODEL_STATUS_CONTRACT_MISMATCH"} <= codes
    detail = next(
        reason for reason in result.reasons if reason["code"] == "MODEL_STATUS_CONTRACT_MISMATCH"
    )
    assert detail["model_status"] == "UNSUPPORTED"
    assert detail["binding_ids"] == ["shipping-status-lookup"]


def test_ec03_unbound_citation_on_in_contract_question_is_held() -> None:
    contract = load_contract()
    corpus = load_corpus(CORPUS_SRC)
    hits = corpus.search(IN_CONTRACT_TEXT, top_k=3)
    status_binding = next(
        binding for binding in contract.bindings if binding.binding_id == "shipping-status-lookup"
    )
    bound = status_binding.answer_sections
    unbound_hit = next(
        (hit for hit in hits if (hit.doc_id, hit.section_id) not in bound), None
    )
    assert unbound_hit is not None, "test requires an unbound retrieval hit"
    section = corpus.get_section(unbound_hit.doc_id, unbound_hit.section_id)
    parsed = {
        "category": section.document_category,
        "questions": [
            {"index": 0, "text": IN_CONTRACT_TEXT, "status": "SUPPORTED", "citation_ids": ["c1"]}
        ],
        "citations": [{"id": "c1", "ref": f"D{unbound_hit.rank}", "quote": section.text}],
        "draft": f"{section.title} 안내: {section.text}",
        "ticket_action": {
            "command": "create_ticket",
            "category": section.document_category,
            "summary": f"{section.title} 문의",
        },
    }
    result = gate_for(IN_CONTRACT_TEXT, parsed, contract=contract)
    assert result.gate_status == "HOLD"
    codes = {reason["code"] for reason in result.reasons}
    assert "CONTRACT_CITATION_OUT_OF_SCOPE" in codes


def test_ec04_flag_off_keeps_gate_unchanged() -> None:
    parsed = valid_response(
        "faq-shipping-001",
        "tracking",
        category="shipping",
        question_text=IN_CONTRACT_TEXT,
    )
    with_contract_off = gate_for(IN_CONTRACT_TEXT, parsed, contract=None)
    legacy = gate_for(IN_CONTRACT_TEXT, parsed)
    assert with_contract_off.gate_status == "PASS"
    assert with_contract_off.reasons == legacy.reasons == []
    out_parsed = valid_response(
        "faq-account-001",
        "account-withdraw",
        category="other",
        question_text=OUT_CONTRACT_TEXT,
    )
    out_off = gate_for(OUT_CONTRACT_TEXT, out_parsed, contract=None)
    contract_codes = {"OUT_OF_EVIDENCE_CONTRACT", "MODEL_STATUS_CONTRACT_MISMATCH", "CONTRACT_CITATION_OUT_OF_SCOPE"}
    assert not ({reason["code"] for reason in out_off.reasons} & contract_codes)


# ------------------------------------------------------- service integration


def make_contract_client(tmp_path: Path, provider, contract_path: Path) -> TestClient:
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        restricted_evidence_contract=True,
        evidence_contract_path=contract_path,
    )
    app = create_app(settings, provider=provider, sandbox=SpySandbox())
    return TestClient(app)


def test_ec02_service_holds_out_of_contract_inquiry_and_blocks_approval(tmp_path: Path) -> None:
    contract_path = tmp_path / "evidence_contract.json"
    shutil.copyfile(CONTRACT_SRC, contract_path)
    client = make_contract_client(tmp_path, static_provider(), contract_path)
    created = client.post("/inquiries", json={"text": OUT_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    proposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposed["inquiry"]["state"] == "HOLD"
    codes = {reason["code"] for reason in proposed["proposal"]["hold_reasons"]}
    assert "OUT_OF_EVIDENCE_CONTRACT" in codes
    approval = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
        headers={"X-Reviewer-Token": REVIEWER_TOKEN},
    )
    assert approval.status_code == 409
    assert approval.json()["detail"]["code"] == "GATE_HOLD_BLOCKS_APPROVAL"


def test_ec04_service_binds_contract_and_blocks_execution_after_change(tmp_path: Path) -> None:
    contract_path = tmp_path / "evidence_contract.json"
    shutil.copyfile(CONTRACT_SRC, contract_path)
    client = make_contract_client(tmp_path, static_provider(), contract_path)
    created = client.post("/inquiries", json={"text": IN_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    proposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposed["inquiry"]["state"] == "PROPOSED", proposed["proposal"]["hold_reasons"]
    contract_event = next(
        event
        for event in proposed["events"]
        if event["event_type"] == "PROPOSAL_CREATED"
    )
    assert contract_event["payload"]["evidence_contract"]["version"] == "evidence-contract-2026-12-27.1"

    approval = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
        headers={"X-Reviewer-Token": REVIEWER_TOKEN},
    )
    assert approval.status_code == 200

    payload = json.loads(contract_path.read_text(encoding="utf-8"))
    payload["bindings"].append(
        {
            "binding_id": "zz-extra-binding",
            "category": "exchange",
            "trigger_any": ["추가바인딩"],
            "applies_when_any": [],
            "answer_sections": [{"doc_id": "faq-exchange-001", "section_id": "exchange-size-color"}],
            "answer_sentences": [
                "배송 완료 후 7일 이내에 미사용 상태라면 사이즈·색상 교환을 요청할 수 있습니다."
            ],
        }
    )
    contract_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    executed = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={"X-Reviewer-Token": REVIEWER_TOKEN, "Idempotency-Key": "p120-binding-1"},
    )
    assert executed.status_code == 409
    detail = executed.json()["detail"]
    assert detail["code"] == "APPROVAL_INVALIDATED"
    assert "APPROVAL_BINDING_MISMATCH" in detail["reasons"]
    ticket = client.get(f"/inquiries/{inquiry_id}/ticket")
    assert ticket.status_code in {404, 409}


def test_ec04_service_executes_approved_in_contract_ticket_once(tmp_path: Path) -> None:
    contract_path = tmp_path / "evidence_contract.json"
    shutil.copyfile(CONTRACT_SRC, contract_path)
    provider = static_provider()
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        restricted_evidence_contract=True,
        evidence_contract_path=contract_path,
    )
    spy = SpySandbox()
    app = create_app(settings, provider=provider, sandbox=spy)
    client = TestClient(app)
    created = client.post("/inquiries", json={"text": IN_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    proposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposed["inquiry"]["state"] == "PROPOSED", proposed["proposal"]["hold_reasons"]
    approval = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
        headers={"X-Reviewer-Token": REVIEWER_TOKEN},
    )
    assert approval.status_code == 200
    first = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={"X-Reviewer-Token": REVIEWER_TOKEN, "Idempotency-Key": "p120-once-1"},
    )
    assert first.status_code == 200
    assert first.json()["inquiry"]["state"] == "EXECUTED"
    repeat = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={"X-Reviewer-Token": REVIEWER_TOKEN, "Idempotency-Key": "p120-once-1"},
    )
    assert repeat.status_code == 200
    assert len(spy.create_calls) == 1


def test_ec01_service_fails_loudly_on_invalid_contract(tmp_path: Path) -> None:
    contract_path = tampered_contract(
        tmp_path / "invalid", lambda payload: payload.update(policy_status="human-approved")
    )
    client = make_contract_client(tmp_path, static_provider(), contract_path)
    created = client.post("/inquiries", json={"text": IN_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    response = client.post(f"/inquiries/{inquiry_id}/propose")
    assert response.status_code == 500
    assert response.json()["detail"]["code"] == "EVIDENCE_CONTRACT_INVALID"
