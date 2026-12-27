"""P11.4 optional content-free citation observation preserves the HOLD boundary."""
from __future__ import annotations

import json
import sqlite3
from copy import deepcopy

from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.main import create_app
from app.per_question import PerQuestionOllamaProvider
from app.providers import CompositionComponentFact, CompositionDiagnostic, ModelCallResult
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from tests.conftest import CORPUS_SRC, make_settings, valid_response

INQUIRY = ("상담과 배송 화면을 묻습니다.\n"
           "1) 상담 티켓은 영업일 기준 언제 확인하나요?\n"
           "2) 배송 조회 아이콘은 무슨 색인가요?")


def test_v4_only_adds_allowlisted_emitted_citation_presence():
    facts = (CompositionComponentFact("SUPPORTED", "matching", "same", "same", "yes", "yes"),
             CompositionComponentFact("UNSUPPORTED", "absent", "different", "same", "yes", "no"))
    default = CompositionDiagnostic("category_mismatch", 1, facts).to_record()
    detailed = CompositionDiagnostic("category_mismatch", 1, facts, include_emitted_citation=True).to_record()
    assert default["schema_version"] == 2
    assert set(default["component_facts"][0]) == {
        "status", "action_state", "category_relation", "evidence_category_relation", "selected_citation"}
    assert detailed["schema_version"] == 4
    assert [fact["emitted_citation"] for fact in detailed["component_facts"]] == ["yes", "no"]
    unsafe = CompositionComponentFact("secret", "secret", "secret", "secret", "secret", "secret")
    assert set(unsafe.to_record(include_emitted=True).values()) == {"unknown"}


def test_v4_http_keeps_same_hold_and_no_post(tmp_path, sandbox_server, monkeypatch):
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(INQUIRY)
    hits, _ = select_retrieval_hits(corpus, INQUIRY, questions, focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id, question_text=q, ref="D1")
                  for q, hit in zip(questions, hits, strict=True)]
    components[0]["category"] = "other"
    components[0]["ticket_action"]["category"] = "other"
    components[1]["category"] = "shipping"
    components[1]["questions"][0]["status"] = "UNSUPPORTED"
    components[1]["ticket_action"] = None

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
    for detailed in (False, True):
        settings = make_settings(tmp_path, CORPUS_SRC, model_provider="ollama", model_per_question=True, model_component_repair=False,
                                 model_quote_draft=True, focused_retrieval=True,
                                 model_phase_diagnostics=True, model_unsupported_category_hold=True,
                                 model_component_citation_diagnostics=detailed,
                                 sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"])
        client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
        created = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
        data = client.post(f"/inquiries/{created['id']}/propose").json()
        assert data["inquiry"]["state"] == "HOLD"
        assert [item["code"] for item in data["proposal"]["hold_reasons"]] == ["MODEL_INVALID_JSON"]
        diag = next(event["payload"]["model_attempts"][0]["composition_diagnostic"]
                    for event in data["events"] if event["event_type"] == "PROPOSAL_CREATED")
        assert diag["stage"] == "citation_contract"
        assert diag["schema_version"] == (4 if detailed else 2)
        if detailed:
            assert diag["component_facts"][1]["selected_citation"] == "yes"
            assert diag["component_facts"][1]["emitted_citation"] == "yes"
            assert "아이콘" not in json.dumps(diag, ensure_ascii=False)
        review = client.post(f"/inquiries/{created['id']}/review",
                             json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                             headers={"X-Reviewer-Token": settings.reviewer_token})
        assert review.status_code == 409
        execution = client.post(f"/inquiries/{created['id']}/execute",
                                headers={"X-Reviewer-Token": settings.reviewer_token,
                                         "Idempotency-Key": f"p114-hold-{int(detailed)}"})
        assert execution.status_code == 409
        observed.append((data["inquiry"]["state"], data["proposal"]["hold_reasons"]))
    assert observed[0] == observed[1]
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
