"""P11.2 status prompt and P11.3 safe composition boundary."""
from __future__ import annotations

import sqlite3
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.main import create_app
from app.per_question import CompositionError, PerQuestionOllamaProvider, compose_question_proposals
from app.providers import ModelCallResult, build_messages, prompt_content_sha256
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from tests.conftest import CORPUS_SRC, make_settings, valid_response

INQUIRY = ("교환과 재고 표시를 묻습니다.\n1) 불량 상품은 교환할 수 있나요?\n"
           "2) 상품 재고 화면의 글자 크기는 몇 단계인가요?")


def components_for(inquiry: str):
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(inquiry)
    hits, _ = select_retrieval_hits(corpus, inquiry, questions, focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id, question_text=q, ref="D1")
                  for q, hit in zip(questions, hits, strict=True)]
    return questions, hits, components


def unsupported(value: dict):
    value["questions"][0]["status"] = "UNSUPPORTED"
    value["questions"][0]["citation_ids"] = []
    value["citations"] = []
    value["ticket_action"] = None


def test_status_guidance_is_opt_in_and_provenance_changes():
    questions, hits, _ = components_for(INQUIRY)
    base = build_messages(inquiry_text=INQUIRY, questions=questions[:1], hits=hits[:1])
    candidate = build_messages(inquiry_text=INQUIRY, questions=questions[:1], hits=hits[:1],
                               status_guidance=True)
    assert base[1] == candidate[1]
    assert "부정적인 답변도" not in base[0]["content"]
    assert "부정적인 답변도" in candidate[0]["content"]
    assert prompt_content_sha256() != prompt_content_sha256(include_status_guidance=True)


@pytest.mark.parametrize("mode", ["off", "on", "evidence", "action", "uncertain", "both_unsupported", "supported_mismatch"])
def test_category_relaxation_only_for_clean_unsupported_component(mode):
    questions, hits, components = components_for(INQUIRY)
    components[0]["category"] = "exchange"
    components[0]["ticket_action"]["category"] = "exchange"
    components[1]["category"] = "product"
    components[1]["ticket_action"]["category"] = "product"
    if mode != "supported_mismatch":
        unsupported(components[1])
    if mode == "evidence":
        components[1]["citations"] = [{"id": "c1", "ref": "D1", "quote": hits[1].quote[:10]}]
    if mode == "action":
        components[1]["ticket_action"] = {"command": "create_ticket", "category": "product", "summary": "재고"}
    if mode == "uncertain":
        components[1]["questions"][0]["status"] = "UNCERTAIN"
    if mode == "both_unsupported":
        unsupported(components[0])
    if mode == "on":
        combined, _ = compose_question_proposals(components, questions, hits,
                                                 unsupported_category_hold=True, quote_draft=True)
        assert combined["category"] == "exchange"
        assert [q["status"] for q in combined["questions"]] == ["SUPPORTED", "UNSUPPORTED"]
        assert combined["ticket_action"] is None
    else:
        with pytest.raises(CompositionError):
            compose_question_proposals(components, questions, hits,
                                       unsupported_category_hold=mode != "off", quote_draft=True)


def test_unsupported_first_preserves_supported_category():
    questions, hits, components = components_for(INQUIRY)
    unsupported(components[0])
    components[0]["category"] = "exchange"
    components[1]["category"] = "product"
    components[1]["ticket_action"]["category"] = "product"
    combined, _ = compose_question_proposals(components, questions, hits, unsupported_category_hold=True)
    assert combined["category"] == "product" and combined["ticket_action"] is None


def test_same_category_unsupported_evidence_keeps_legacy_gate_path():
    questions, hits, components = components_for(INQUIRY)
    unsupported(components[1])
    components[1]["category"] = components[0]["category"]
    components[1]["citations"] = [{"id": "c1", "ref": "D1", "quote": hits[1].quote[:10]}]
    baseline, _ = compose_question_proposals(components, questions, hits)
    candidate, _ = compose_question_proposals(components, questions, hits, unsupported_category_hold=True)
    assert baseline == candidate


def test_candidate_preserves_http_hold_review_and_no_post(tmp_path, sandbox_server, monkeypatch):
    questions, hits, components = components_for(INQUIRY)
    components[0]["category"] = "exchange"
    components[0]["ticket_action"]["category"] = "exchange"
    components[1]["category"] = "product"
    unsupported(components[1])
    settings = make_settings(tmp_path, CORPUS_SRC, model_provider="ollama", model_per_question=True, model_component_repair=False,
                             model_quote_draft=True, focused_retrieval=True,
                             model_unsupported_category_hold=True,
                             sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"])

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            index = questions.index(kwargs["questions"][0])
            return ModelCallResult(call_id=f"stub-{index}", model_name="fixture-ollama",
                                   model_digest="synthetic-digest", prompt_version="prompt-v7",
                                   parsed=deepcopy(components[index]))

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
    created = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    data = client.post(f"/inquiries/{created['id']}/propose").json()
    assert data["inquiry"]["state"] == "HOLD"
    assert "QUESTION_UNSUPPORTED" in {item["code"] for item in data["proposal"]["hold_reasons"]}
    review = client.post(f"/inquiries/{created['id']}/review",
                         json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                         headers={"X-Reviewer-Token": settings.reviewer_token})
    assert review.status_code == 409
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
