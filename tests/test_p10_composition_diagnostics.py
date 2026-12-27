"""P10 content-free question-composition stage and HOLD boundary checks."""

from __future__ import annotations

import json
import sqlite3
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.main import create_app
from app.per_question import CompositionError, PerQuestionOllamaProvider, compose_question_proposals
from app.providers import CompositionComponentFact, CompositionDiagnostic, ModelCallResult
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from tests.conftest import CORPUS_SRC, make_settings, valid_response


def test_composition_error_stages_are_fixed_and_diagnostic_values_are_allowlisted():
    corpus = load_corpus(CORPUS_SRC)
    inquiry = "쿠폰 적용과 재고를 묻습니다.\n1) 주문 완료 뒤 쿠폰을 교체할 수 있나요?\n2) 재입고 알림은 어디서 신청하나요?"
    questions = split_questions(inquiry)
    hits, _ = select_retrieval_hits(corpus, inquiry, questions, focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id, question_text=q, ref="D1")
                  for q, hit in zip(questions, hits, strict=True)]
    other = deepcopy(components)
    other[1]["category"] = "other"
    other[1]["ticket_action"]["category"] = "other"
    with pytest.raises(CompositionError) as exc:
        compose_question_proposals(other, questions, hits, quote_draft=True)
    assert exc.value.stage == "category_mismatch" and exc.value.question_index == 1
    missing = deepcopy(components)
    missing[0]["questions"][0]["citation_ids"] = ["unknown"]
    with pytest.raises(CompositionError) as exc:
        compose_question_proposals(missing, questions, hits, quote_draft=True)
    assert exc.value.stage == "citation_contract" and exc.value.question_index == 0
    poisoned = CompositionDiagnostic("secret prompt", True).to_record()
    assert poisoned == {"schema_version": 1, "stage": "unknown", "question_index": None}
    poisoned_v2 = CompositionDiagnostic("secret prompt", True, (
        CompositionComponentFact("secret question", "secret action", "secret category", "secret ref", "secret quote"),
    )).to_record()
    assert poisoned_v2 == {"schema_version": 2, "stage": "unknown", "question_index": None,
                           "component_facts": [{"status": "unknown", "action_state": "unknown",
                                                "category_relation": "unknown", "evidence_category_relation": "unknown",
                                                "selected_citation": "unknown"}]}


@pytest.mark.parametrize("mutation,stage,index,action_state,category_relation", [
    ("category", "category_mismatch", 1, "matching", "different"),
    ("missing_action_and_later_category", "action_contract", 0, "absent", "different"),
    ("action_category", "action_contract", 0, "mismatched", "same"),
])
def test_component_diagnostic_keeps_http_hold_and_no_post(
    tmp_path, sandbox_server, monkeypatch, mutation, stage, index, action_state, category_relation,
):
    inquiry = "상품 상세 안내를 확인합니다.\n1) 주문 완료 뒤 쿠폰을 교체할 수 있나요?\n2) 재입고 알림은 어디서 신청하나요?"
    settings = make_settings(tmp_path, CORPUS_SRC, model_provider="ollama",
                             model_per_question=True, model_component_repair=False, model_quote_draft=True,
                             focused_retrieval=True, model_phase_diagnostics=True,
                             sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"])
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(inquiry)
    hits, _ = select_retrieval_hits(corpus, inquiry, questions, focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id, question_text=q, ref="D1")
                  for q, hit in zip(questions, hits, strict=True)]
    if mutation in ("category", "missing_action_and_later_category"):
        components[1]["category"] = "other"
        components[1]["ticket_action"]["category"] = "other"
    if mutation == "missing_action_and_later_category":
        components[0]["ticket_action"] = None
    if mutation == "action_category":
        components[0]["ticket_action"]["category"] = "other"

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            index = questions.index(kwargs["questions"][0])
            return ModelCallResult(call_id=f"stub-{index}", model_name="fixture-ollama",
                                   model_digest="synthetic-digest", prompt_version="prompt-v7",
                                   parsed=components[index])

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
    created = client.post("/inquiries", json={"text": inquiry, "synthetic": True}).json()
    response = client.post(f"/inquiries/{created['id']}/propose")
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry"]["state"] == "HOLD"
    assert data["proposal"]["payload"] is None
    attempts = next(event["payload"]["model_attempts"] for event in data["events"]
                    if event["event_type"] == "PROPOSAL_CREATED")
    diagnostic = attempts[0]["composition_diagnostic"]
    assert set(diagnostic) == {"schema_version", "stage", "question_index", "component_facts"}
    assert (diagnostic["schema_version"], diagnostic["stage"], diagnostic["question_index"]) == (2, stage, index)
    assert len(diagnostic["component_facts"]) == 2
    assert diagnostic["component_facts"][0]["action_state"] == action_state
    assert diagnostic["component_facts"][1]["category_relation"] == category_relation
    assert "쿠폰" not in json.dumps(diagnostic, ensure_ascii=False)
    review = client.post(f"/inquiries/{created['id']}/review",
                         json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                         headers={"X-Reviewer-Token": settings.reviewer_token})
    assert review.status_code == 409
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0


def test_mixed_unsupported_component_keeps_http_hold_and_no_post(tmp_path, sandbox_server, monkeypatch):
    inquiry = "상품 두 가지를 묻습니다.\n1) 주문 완료 뒤 쿠폰을 교체할 수 있나요?\n2) 재입고 알림은 어디서 신청하나요?"
    settings = make_settings(tmp_path, CORPUS_SRC, model_provider="ollama",
                             model_per_question=True, model_component_repair=False, model_quote_draft=True,
                             focused_retrieval=True, model_phase_diagnostics=True,
                             sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"])
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(inquiry)
    hits, _ = select_retrieval_hits(corpus, inquiry, questions, focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id, question_text=q, ref="D1")
                  for q, hit in zip(questions, hits, strict=True)]
    components[1]["questions"][0]["status"] = "UNSUPPORTED"
    components[1]["questions"][0]["citation_ids"] = []
    components[1]["ticket_action"] = None

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            index = questions.index(kwargs["questions"][0])
            return ModelCallResult(call_id=f"stub-{index}", model_name="fixture-ollama",
                                   model_digest="synthetic-digest", prompt_version="prompt-v7",
                                   parsed=components[index])

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
    created = client.post("/inquiries", json={"text": inquiry, "synthetic": True}).json()
    response = client.post(f"/inquiries/{created['id']}/propose")
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry"]["state"] == "HOLD"
    assert "QUESTION_UNSUPPORTED" in {reason["code"] for reason in data["proposal"]["hold_reasons"]}
    diagnostic = next(event["payload"]["model_attempts"][0]["composition_diagnostic"]
                      for event in data["events"] if event["event_type"] == "PROPOSAL_CREATED")
    assert diagnostic["stage"] == "complete"
    assert [fact["status"] for fact in diagnostic["component_facts"]] == ["SUPPORTED", "UNSUPPORTED"]
    review = client.post(f"/inquiries/{created['id']}/review",
                         json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                         headers={"X-Reviewer-Token": settings.reviewer_token})
    assert review.status_code == 409
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
