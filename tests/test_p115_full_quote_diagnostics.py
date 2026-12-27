"""P11.5 full-section observation is content-free and cannot approve a HOLD."""
from __future__ import annotations

import json
import sqlite3
from copy import deepcopy

from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.main import create_app
from app.per_question import PerQuestionOllamaProvider, component_facts
from app.providers import CompositionComponentFact, CompositionDiagnostic, ModelCallResult
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from tests.conftest import CORPUS_SRC, make_settings, valid_response

INQUIRY = ("배송 안내 두 가지를 확인합니다.\n"
           "1) 송장 번호는 어디에서 확인할 수 있나요?\n"
           "2) 일반 택배는 보통 몇 영업일 안에 도착하나요?")


def _components():
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(INQUIRY)
    hits, _ = select_retrieval_hits(corpus, INQUIRY, questions, focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id, category="shipping",
                                 question_text=question, quote=hit.quote, ref="D1")
                  for question, hit in zip(questions, hits, strict=True)]
    components[1]["ticket_action"] = None
    return corpus, questions, hits, components


def test_v5_full_hit_requires_every_selected_emitted_full_quote():
    corpus, _, hits, components = _components()
    facts = component_facts(components, hits, corpus, include_full_hit=True, questions=split_questions(INQUIRY))
    assert [fact.selected_full_hit for fact in facts] == ["yes", "yes"]
    partial = deepcopy(components)
    partial[1]["citations"][0]["quote"] = hits[1].quote.split(".")[0] + "."
    assert component_facts(partial, hits, corpus, include_full_hit=True,
                           questions=split_questions(INQUIRY))[1].selected_full_hit == "no"
    extra = deepcopy(components)
    extra[0]["citations"].append({"id": "c2", "ref": "D1", "quote": hits[0].quote})
    assert component_facts(extra, hits, corpus, include_full_hit=True,
                           questions=split_questions(INQUIRY))[0].selected_full_hit == "no"
    untrusted = CompositionComponentFact("SUPPORTED", "matching", "same", "same", "yes", "yes", "secret")
    assert untrusted.to_record(include_full_hit=True)["selected_full_hit"] == "unknown"
    assert CompositionDiagnostic("action_contract", 1, facts, include_full_hit=True).to_record()["schema_version"] == 5


def test_v5_http_preserves_hold_approval_and_execution_boundary(tmp_path, sandbox_server, monkeypatch):
    _, questions, _, components = _components()

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            index = questions.index(kwargs["questions"][0])
            return ModelCallResult(call_id=f"stub-{index}", model_name="fixture-ollama",
                                   model_digest="synthetic-digest", prompt_version="prompt-v7",
                                   parsed=deepcopy(components[index]))

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    observed = []
    for enabled in (False, True):
        settings = make_settings(tmp_path, CORPUS_SRC, model_provider="ollama", model_per_question=True, model_component_repair=False,
                                 model_quote_draft=True, focused_retrieval=True,
                                 model_phase_diagnostics=True, model_component_citation_diagnostics=True,
                                 model_component_full_quote_diagnostics=enabled,
                                 sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"])
        client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
        created = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
        data = client.post(f"/inquiries/{created['id']}/propose").json()
        assert data["inquiry"]["state"] == "HOLD"
        assert [item["code"] for item in data["proposal"]["hold_reasons"]] == ["MODEL_INVALID_JSON"]
        diag = next(event["payload"]["model_attempts"][0]["composition_diagnostic"]
                    for event in data["events"] if event["event_type"] == "PROPOSAL_CREATED")
        assert diag["stage"] == "action_contract"
        assert diag["schema_version"] == (5 if enabled else 4)
        if enabled:
            assert [fact["selected_full_hit"] for fact in diag["component_facts"]] == ["yes", "yes"]
            assert [fact["question_text_matches"] for fact in diag["component_facts"]] == ["yes", "yes"]
            assert "송장" not in json.dumps(diag, ensure_ascii=False)
        review = client.post(f"/inquiries/{created['id']}/review",
                             json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                             headers={"X-Reviewer-Token": settings.reviewer_token})
        assert review.status_code == 409
        execution = client.post(f"/inquiries/{created['id']}/execute",
                                headers={"X-Reviewer-Token": settings.reviewer_token,
                                         "Idempotency-Key": f"p115-hold-{int(enabled)}"})
        assert execution.status_code == 409
        observed.append((data["inquiry"]["state"], data["proposal"]["hold_reasons"]))
    assert observed[0] == observed[1]
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
