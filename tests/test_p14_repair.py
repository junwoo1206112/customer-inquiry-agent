"""P14 component repair retry: bounded, whole-replacement, flag-off regression."""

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

INQUIRY = "배송 조회와 기간을 확인합니다.\n1) 주문 상세에서 송장 번호를 어디서 확인하나요?\n2) 일반 택배 배송은 보통 며칠 걸리나요?"


@pytest.mark.parametrize("mode,expected_state,expected_repair,expected_outcome", [
    ("off", "HOLD", 0, None),
    ("inner_recovered", "PROPOSED", 1, "repair_accepted"),
    ("inner_still_bad", "HOLD", 1, "repair_error"),
    ("inner_timeout_not_repaired", "HOLD", 0, "not_needed"),
    ("action_recovered", "PROPOSED", 1, "repair_accepted"),
    ("action_repair_bad", "HOLD", 1, "repair_invalid"),
    ("category_recovered", "PROPOSED", 1, "repair_accepted"),
    ("coverage_recovered", "PROPOSED", 1, "repair_accepted"),
    ("digest_flip", "HOLD", 1, "digest_mismatch"),
    ("repair_error", "HOLD", 1, "repair_error"),
])
def test_p1401_component_repair_bounded_and_safe(
    tmp_path, sandbox_server, monkeypatch, mode, expected_state, expected_repair, expected_outcome,
):
    settings = make_settings(
        tmp_path, CORPUS_SRC, model_provider="ollama", model_per_question=True,
        model_component_repair=mode != "off", model_quote_draft=True,
        focused_retrieval=True, model_phase_diagnostics=True,
        sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"],
    )
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(INQUIRY)
    hits, _ = select_retrieval_hits(corpus, INQUIRY, questions, focused=True, top_k=3)
    responses = [valid_response(hit.doc_id, hit.section_id, category="shipping", question_text=q, ref="D1")
                 for q, hit in zip(questions, hits, strict=True)]
    if mode in ("off", "inner_recovered", "inner_still_bad", "repair_error", "digest_flip"):
        responses[0] = None  # first call fails with invalid JSON
    if mode == "inner_timeout_not_repaired":
        responses[0] = "timeout"
    if mode in ("action_recovered", "action_repair_bad"):
        responses[0]["ticket_action"] = None
    if mode == "category_recovered":
        responses[1]["category"] = "other"
        responses[1]["ticket_action"]["category"] = "other"
    if mode == "coverage_recovered":
        responses[0]["questions"][0]["text"] = "전혀 다른 질문 문장"
    repair_count = 0
    hints: list[str | None] = []

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            nonlocal repair_count
            index = questions.index(kwargs["questions"][0])
            if kwargs.get("_repair_hint"):
                repair_count += 1
                hints.append(kwargs["_repair_hint"])
                value = deepcopy(valid_response(hits[index].doc_id, hits[index].section_id,
                                                category="shipping", question_text=questions[index], ref="D1"))
                if mode == "inner_still_bad":
                    return ModelCallResult(
                        call_id=f"stub-repair-{index}", model_name="fixture-ollama",
                        model_digest="synthetic-digest", prompt_version="prompt-v7",
                        parsed=None, error_code="MODEL_INVALID_JSON",
                    )
                if mode == "action_repair_bad":
                    value["ticket_action"] = None
                return ModelCallResult(
                    call_id=f"stub-repair-{index}", model_name="fixture-ollama",
                    model_digest=("different" if mode == "digest_flip" else "synthetic-digest"),
                    prompt_version="prompt-v7", parsed=value,
                    error_code="MODEL_TIMEOUT" if mode == "repair_error" else None,
                )
            hints.append(None)
            if responses[index] is None:
                return ModelCallResult(
                    call_id=f"stub-{index}", model_name="fixture-ollama",
                    model_digest="synthetic-digest", prompt_version="prompt-v7",
                    parsed=None, error_code="MODEL_INVALID_JSON",
                )
            if responses[index] == "timeout":
                return ModelCallResult(
                    call_id=f"stub-{index}", model_name="fixture-ollama",
                    model_digest="synthetic-digest", prompt_version="prompt-v7",
                    parsed=None, error_code="MODEL_TIMEOUT",
                )
            return ModelCallResult(
                call_id=f"stub-{index}", model_name="fixture-ollama",
                model_digest="synthetic-digest", prompt_version="prompt-v7",
                parsed=deepcopy(responses[index]),
            )

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
    created = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    data = client.post(f"/inquiries/{created['id']}/propose").json()
    assert data["inquiry"]["state"] == expected_state
    assert repair_count == expected_repair
    diagnostic = next(event["payload"]["model_attempts"][0]["composition_diagnostic"]
                      for event in data["events"] if event["event_type"] == "PROPOSAL_CREATED")
    if mode != "off":
        assert diagnostic["schema_version"] == 3
        assert diagnostic.get("retry_outcome") == expected_outcome
        assert "배송" not in json.dumps(diagnostic, ensure_ascii=False)
    else:
        assert data["proposal"]["prompt_version"].endswith("+quote-draft-v1")
    if mode == "category_recovered":
        assert hints[-1] is not None and "shipping" in hints[-1]
        assert "{" not in hints[-1]
    if mode == "inner_timeout_not_repaired":
        assert data["proposal"]["hold_reasons"][0]["code"] == "MODEL_TIMEOUT"
    if mode != "off":
        assert data["proposal"]["prompt_version"].endswith("+component-repair-v1")
    with sqlite3.connect(sandbox_server["db_path"]) as conn:
        assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
    headers = {"X-Reviewer-Token": settings.reviewer_token}
    if expected_state == "HOLD":
        review = client.post(f"/inquiries/{created['id']}/review",
                             json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                             headers=headers)
        assert review.status_code == 409
        with sqlite3.connect(sandbox_server["db_path"]) as conn:
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
    else:
        approved = client.post(f"/inquiries/{created['id']}/review",
                               json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
                               headers=headers)
        assert approved.status_code == 200
        execution_headers = {**headers, "Idempotency-Key": f"p14-{mode}-0001"}
        first = client.post(f"/inquiries/{created['id']}/execute", headers=execution_headers)
        second = client.post(f"/inquiries/{created['id']}/execute", headers=execution_headers)
        assert first.status_code == 200 and second.status_code == 200
        assert first.json()["inquiry"]["state"] == "EXECUTED"
        with sqlite3.connect(sandbox_server["db_path"]) as conn:
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 1


def test_p1402_flag_off_matches_action_retry_off_behaviour(tmp_path, sandbox_server, monkeypatch):
    """With repair off, a component action omission still fails exactly as before."""
    settings = make_settings(
        tmp_path, CORPUS_SRC, model_provider="ollama", model_per_question=True,
        model_component_repair=False, model_quote_draft=True,
        focused_retrieval=True, model_phase_diagnostics=True,
        sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"],
    )
    corpus = load_corpus(CORPUS_SRC)
    questions = split_questions(INQUIRY)
    hits, _ = select_retrieval_hits(corpus, INQUIRY, questions, focused=True, top_k=3)
    responses = [valid_response(hit.doc_id, hit.section_id, category="shipping", question_text=q, ref="D1")
                 for q, hit in zip(questions, hits, strict=True)]
    responses[0]["ticket_action"] = None
    repair_calls = 0

    class StubOllama:
        def __init__(self, _settings):
            pass

        def propose(self, **kwargs):
            nonlocal repair_calls
            if kwargs.get("_repair_hint") or kwargs.get("_retry"):
                repair_calls += 1
            index = questions.index(kwargs["questions"][0])
            return ModelCallResult(
                call_id=f"stub-{index}", model_name="fixture-ollama",
                model_digest="synthetic-digest", prompt_version="prompt-v7",
                parsed=deepcopy(responses[index]),
            )

    monkeypatch.setattr("app.per_question.OllamaProvider", StubOllama)
    client = TestClient(create_app(settings, provider=PerQuestionOllamaProvider(settings)))
    created = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    data = client.post(f"/inquiries/{created['id']}/propose").json()
    assert data["inquiry"]["state"] == "HOLD"
    assert repair_calls == 0
    assert [reason["code"] for reason in data["proposal"]["hold_reasons"]] == ["MODEL_INVALID_JSON"]
    assert not data["proposal"]["prompt_version"].endswith("+component-repair-v1")
