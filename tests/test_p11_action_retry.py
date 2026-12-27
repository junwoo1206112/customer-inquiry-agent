"""P11 complete subproposal retry and safety boundary tests."""
from __future__ import annotations

import json
import sqlite3
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from app.corpus import load_corpus
from app.main import create_app
from app.per_question import PerQuestionOllamaProvider
from app.providers import ModelCallResult
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from tests.conftest import CORPUS_SRC, make_settings, valid_response


@pytest.mark.parametrize("mode,expected_state,expected_retry", [
    ("off", "HOLD", 0),
    ("recovered", "PROPOSED", 1),
    ("still_missing", "HOLD", 1),
    ("status_flip", "HOLD", 1),
    ("category_flip", "HOLD", 1),
    ("bad_quote", "HOLD", 1),
    ("digest_flip", "HOLD", 1),
    ("unverified_digest", "HOLD", 1),
    ("retry_error", "HOLD", 1),
    ("mixed_unsupported", "HOLD", 0),
    ("other_category", "HOLD", 0),
])
def test_retry_requires_one_complete_safe_replacement_and_preserves_approval(
    tmp_path, sandbox_server, monkeypatch, mode, expected_state, expected_retry,
):
    inquiry = "배송 조회와 기간을 확인합니다.\n1) 주문 상세에서 송장 번호를 어디서 확인하나요?\n2) 일반 택배 배송은 보통 며칠 걸리나요?"
    settings = make_settings(
        tmp_path, CORPUS_SRC, model_provider="ollama", model_per_question=True, model_component_repair=False,
        model_per_question_action_retry=mode != "off", model_quote_draft=True,
        focused_retrieval=True, model_phase_diagnostics=True,
        sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"],
    )
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(inquiry)
    hits, _ = select_retrieval_hits(corpus, inquiry, questions, focused=True, top_k=3)
    responses = [valid_response(hit.doc_id, hit.section_id, category="shipping", question_text=q, ref="D1")
                 for q, hit in zip(questions, hits, strict=True)]
    responses[0]["ticket_action"] = None
    if mode == "mixed_unsupported":
        responses[1]["questions"][0]["status"] = "UNSUPPORTED"
        responses[1]["questions"][0]["citation_ids"] = []
        responses[1]["ticket_action"] = None
    if mode == "other_category":
        responses[1]["category"] = "other"
        responses[1]["ticket_action"]["category"] = "other"
    retry_count = 0

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            nonlocal retry_count
            index = questions.index(kwargs["questions"][0])
            retry = kwargs.get("_retry", False)
            if retry:
                retry_count += 1
                value = deepcopy(valid_response(hits[index].doc_id, hits[index].section_id,
                                                category="shipping", question_text=questions[index], ref="D1"))
                if mode == "still_missing":
                    value["ticket_action"] = None
                elif mode == "status_flip":
                    value["questions"][0]["status"] = "UNSUPPORTED"
                    value["questions"][0]["citation_ids"] = []
                    value["ticket_action"] = None
                elif mode == "category_flip":
                    value["category"] = "other"
                    value["ticket_action"]["category"] = "other"
                elif mode == "bad_quote":
                    value["citations"][0]["quote"] = "근거에 없는 위험한 문장"
            else:
                value = deepcopy(responses[index])
            return ModelCallResult(
                call_id=f"stub-{index}-{int(retry)}", model_name="fixture-ollama",
                model_digest=("different" if retry and mode == "digest_flip" else
                              "unverified" if retry and mode == "unverified_digest" else "synthetic-digest"),
                prompt_version="prompt-v7", parsed=value,
                error_code="MODEL_TIMEOUT" if retry and mode == "retry_error" else None,
            )

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
    created = client.post("/inquiries", json={"text": inquiry, "synthetic": True}).json()
    data = client.post(f"/inquiries/{created['id']}/propose").json()
    assert data["inquiry"]["state"] == expected_state
    assert retry_count == expected_retry
    diagnostic = next(event["payload"]["model_attempts"][0]["composition_diagnostic"]
                      for event in data["events"] if event["event_type"] == "PROPOSAL_CREATED")
    if mode != "off":
        assert diagnostic["schema_version"] == 3
        assert "배송" not in json.dumps(diagnostic, ensure_ascii=False)
    if mode == "retry_error":
        assert diagnostic["stage"] == "inner_timeout"
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
    if expected_state == "HOLD":
        review = client.post(f"/inquiries/{created['id']}/review",
                             json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                             headers={"X-Reviewer-Token": settings.reviewer_token})
        assert review.status_code == 409
        with sqlite3.connect(sandbox_server["db_path"]) as conn:
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
    else:
        headers = {"X-Reviewer-Token": settings.reviewer_token}
        approved = client.post(f"/inquiries/{created['id']}/review",
                               json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                               headers=headers)
        assert approved.status_code == 200
        execution_headers = {**headers, "Idempotency-Key": "p11-recovered-0001"}
        first = client.post(f"/inquiries/{created['id']}/execute", headers=execution_headers)
        second = client.post(f"/inquiries/{created['id']}/execute", headers=execution_headers)
        assert first.status_code == 200 and second.status_code == 200
        assert first.json()["inquiry"]["state"] == "EXECUTED"
        with sqlite3.connect(sandbox_server["db_path"]) as conn:
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 1
