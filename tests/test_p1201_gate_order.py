from __future__ import annotations

import json
import shutil
from pathlib import Path

from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.evidence_contract import load_evidence_contract
from app.gate import evaluate_proposal
from app.main import create_app
from app.providers import ModelCallResult
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, SpySandbox, make_settings
from tests.test_p120_contract_gate import CONTRACT_SRC, IN_CONTRACT_TEXT, OUT_CONTRACT_TEXT, static_provider

CONTRACT_CODES = {"OUT_OF_EVIDENCE_CONTRACT", "MODEL_STATUS_CONTRACT_MISMATCH", "CONTRACT_CITATION_OUT_OF_SCOPE"}


def load_contract():
    return load_evidence_contract(CONTRACT_SRC, load_corpus(CORPUS_SRC))


def gate_for(text: str, parsed, *, contract=None, model_error: str | None = None, raw_text: str | None = None):
    corpus = load_corpus(CORPUS_SRC)
    from app.text import split_questions

    questions = split_questions(text)
    hits = corpus.search(text, top_k=3)
    return evaluate_proposal(
        parsed=parsed,
        model_error=model_error,
        model_error_detail="test error" if model_error else None,
        raw_text=raw_text,
        inquiry_text=text,
        questions=questions,
        hits=hits,
        corpus=corpus,
        evidence_contract=contract,
    )


def mixed_text() -> str:
    return (
        "두 가지 문의드립니다.\n"
        "1) 주문한 상품의 배송 상태를 어디에서 확인할 수 있나요?\n"
        "2) 회원 탈퇴는 마이페이지 어디에서 진행할 수 있나요?"
    )


def test_ec06_model_error_still_carries_out_of_contract_verdict() -> None:
    contract = load_contract()
    result = gate_for(OUT_CONTRACT_TEXT, None, contract=contract, model_error="MODEL_TIMEOUT",
                      raw_text="garbage")
    assert result.gate_status == "HOLD"
    codes = {reason["code"] for reason in result.reasons}
    assert "MODEL_TIMEOUT" in codes
    assert "OUT_OF_EVIDENCE_CONTRACT" in codes
    detail = next(
        reason for reason in result.reasons if reason["code"] == "OUT_OF_EVIDENCE_CONTRACT"
    )
    assert detail["question_index"] == 0
    assert detail["contract_version"] == contract.version


def test_ec06_model_error_marks_only_out_of_contract_questions() -> None:
    contract = load_contract()
    result = gate_for(mixed_text(), None, contract=contract, model_error="MODEL_INVALID_JSON",
                      raw_text="{broken")
    indexes = {
        reason["question_index"]
        for reason in result.reasons
        if reason["code"] == "OUT_OF_EVIDENCE_CONTRACT"
    }
    assert indexes == {1}


def test_ec06_non_dict_payload_still_carries_out_of_contract_verdict() -> None:
    contract = load_contract()
    result = gate_for(OUT_CONTRACT_TEXT, ["not", "a", "dict"], contract=contract, raw_text="[]")
    assert result.gate_status == "HOLD"
    codes = {reason["code"] for reason in result.reasons}
    assert "SCHEMA_INVALID" in codes
    assert "OUT_OF_EVIDENCE_CONTRACT" in codes


def test_ec06_pydantic_invalid_payload_still_carries_out_of_contract_verdict() -> None:
    contract = load_contract()
    broken = {"category": "shipping", "questions": []}
    result = gate_for(OUT_CONTRACT_TEXT, broken, contract=contract, raw_text=json.dumps(broken))
    assert result.gate_status == "HOLD"
    codes = {reason["code"] for reason in result.reasons}
    assert "SCHEMA_INVALID" in codes
    assert "OUT_OF_EVIDENCE_CONTRACT" in codes


def test_ec06_in_contract_only_never_synthesizes_model_fields() -> None:
    contract = load_contract()
    result = gate_for(IN_CONTRACT_TEXT, None, contract=contract, model_error="MODEL_UNAVAILABLE")
    assert result.gate_status == "HOLD"
    assert not ({reason["code"] for reason in result.reasons} & CONTRACT_CODES - {"OUT_OF_EVIDENCE_CONTRACT"})
    assert {reason["code"] for reason in result.reasons} == {"MODEL_UNAVAILABLE"}


def test_ec07_flag_off_model_error_is_byte_identical() -> None:
    with_contract_off = gate_for(OUT_CONTRACT_TEXT, None, contract=None, model_error="MODEL_TIMEOUT",
                                 raw_text="garbage")
    legacy = gate_for(OUT_CONTRACT_TEXT, None, model_error="MODEL_TIMEOUT", raw_text="garbage")
    assert with_contract_off.reasons == legacy.reasons
    assert with_contract_off.proposal_hash == legacy.proposal_hash
    assert not ({reason["code"] for reason in legacy.reasons} & CONTRACT_CODES)


def test_ec07_flag_off_schema_invalid_is_byte_identical() -> None:
    off = gate_for(OUT_CONTRACT_TEXT, ["not", "a", "dict"], contract=None, raw_text="[]")
    legacy = gate_for(OUT_CONTRACT_TEXT, ["not", "a", "dict"], raw_text="[]")
    assert off.reasons == legacy.reasons
    assert off.proposal_hash == legacy.proposal_hash
    assert not ({reason["code"] for reason in off.reasons} & CONTRACT_CODES)


def test_ec06_valid_payload_path_keeps_verdict_set() -> None:
    contract = load_contract()
    corpus = load_corpus(CORPUS_SRC)
    from app.text import split_questions
    from tests.conftest import valid_response

    parsed = valid_response(
        "faq-account-001", "account-withdraw", category="other", question_text=OUT_CONTRACT_TEXT
    )
    text = OUT_CONTRACT_TEXT
    questions = split_questions(text)
    hits = corpus.search(text, top_k=3)
    result = evaluate_proposal(
        parsed=parsed, model_error=None, model_error_detail=None, raw_text=None,
        inquiry_text=text, questions=questions, hits=hits, corpus=corpus,
        evidence_contract=contract,
    )
    assert result.gate_status == "HOLD"
    assert "OUT_OF_EVIDENCE_CONTRACT" in {reason["code"] for reason in result.reasons}


def test_ec06_service_model_error_holds_with_contract_reason(tmp_path: Path) -> None:
    contract_path = tmp_path / "evidence_contract.json"
    shutil.copyfile(CONTRACT_SRC, contract_path)

    def failing_provider(**kwargs):
        return ModelCallResult(
            call_id="err-1",
            model_name="static-test-model",
            model_digest="static-v1",
            prompt_version="prompt-v7",
            raw_text=None,
            parsed=None,
            error_code="MODEL_INVALID_JSON",
            error_detail="결함 재현용 고정 오류",
        )

    settings = make_settings(
        tmp_path, CORPUS_SRC,
        restricted_evidence_contract=True,
        evidence_contract_path=contract_path,
    )
    from tests.helpers import StaticProvider

    app = create_app(settings, provider=StaticProvider(failing_provider), sandbox=SpySandbox())
    client = TestClient(app)
    created = client.post("/inquiries", json={"text": OUT_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    proposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposed["inquiry"]["state"] == "HOLD"
    reasons = proposed["proposal"]["hold_reasons"]
    codes = {reason["code"] for reason in reasons}
    assert {"MODEL_INVALID_JSON", "OUT_OF_EVIDENCE_CONTRACT"} <= codes
    approval = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
        headers={"X-Reviewer-Token": REVIEWER_TOKEN},
    )
    assert approval.status_code == 409
    assert approval.json()["detail"]["code"] == "GATE_HOLD_BLOCKS_APPROVAL"


def test_ec06_service_valid_path_unchanged(tmp_path: Path) -> None:
    contract_path = tmp_path / "evidence_contract.json"
    shutil.copyfile(CONTRACT_SRC, contract_path)
    settings = make_settings(
        tmp_path, CORPUS_SRC,
        restricted_evidence_contract=True,
        evidence_contract_path=contract_path,
    )
    spy = SpySandbox()
    app = create_app(settings, provider=static_provider(), sandbox=spy)
    client = TestClient(app)
    created = client.post("/inquiries", json={"text": IN_CONTRACT_TEXT, "synthetic": True})
    inquiry_id = created.json()["id"]
    proposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposed["inquiry"]["state"] == "PROPOSED", proposed["proposal"]["hold_reasons"]
    assert proposed["proposal"]["hold_reasons"] == []
