"""P6 response format follows the real proposal contract without bypassing the gate."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.corpus import load_corpus
from app.main import create_app
from app.providers import build_response_schema, select_response_format
from tests.conftest import CORPUS_SRC, UvicornThread, free_port, make_settings, valid_response
from tests.test_model_adapter import INQUIRY, OllamaState, build_fake_ollama, make_provider


@pytest.fixture
def fake_ollama():
    state = OllamaState()
    server = UvicornThread(build_fake_ollama(state), free_port())
    server.start()
    try:
        yield {"url": server.url, "state": state}
    finally:
        server.stop()


def test_schema_matches_ref_and_ticket_action_contract() -> None:
    hits = load_corpus(CORPUS_SRC).search(INQUIRY, top_k=3)
    schema = build_response_schema([INQUIRY], hits)
    citation = schema["properties"]["citations"]["items"]
    action = schema["properties"]["ticket_action"]["anyOf"][0]
    question = schema["properties"]["questions"]["items"]
    assert set(citation["properties"]) == {"id", "ref", "quote"}
    assert citation["properties"]["ref"]["enum"] == [f"D{x.rank}" for x in hits]
    assert set(action["required"]) == {"command", "category", "summary"}
    assert "draft" not in action["properties"]
    assert question["properties"]["index"]["enum"] == [0]
    assert question["properties"]["text"]["enum"] == [INQUIRY]


def test_one_question_uses_schema_and_multi_question_falls_back(tmp_path, fake_ollama) -> None:
    provider = make_provider(tmp_path, fake_ollama["url"], model_structured_output=True)
    corpus = load_corpus(CORPUS_SRC)
    hits = corpus.search(INQUIRY, top_k=3)
    provider.propose(
        inquiry_id="inq_one", inquiry_text=INQUIRY, questions=[INQUIRY], hits=hits, corpus=corpus
    )
    assert fake_ollama["state"].last_request["format"] == build_response_schema([INQUIRY], hits)
    provider.propose(
        inquiry_id="inq_two", inquiry_text=INQUIRY,
        questions=[INQUIRY, "다른 질문은요?"], hits=hits, corpus=corpus,
    )
    assert fake_ollama["state"].last_request["format"] == "json"
    _, mode, sha = select_response_format([INQUIRY], hits, structured_output=True)
    assert mode == "single-question-schema-v1" and sha and len(sha) == 64
    _, mode, sha = select_response_format([INQUIRY], hits, structured_output=False)
    assert (mode, sha) == ("json-v1", None)


def test_schema_mode_still_holds_missing_ticket_action(tmp_path) -> None:
    class MissingActionProvider:
        def propose(self, **kwargs):
            from app.providers import ModelCallResult

            payload = valid_response(
                "faq-shipping-001", "tracking", category="shipping",
                question_text=INQUIRY,
            )
            payload["ticket_action"] = None
            return ModelCallResult(
                call_id="p6-test", model_name="fixture", model_digest="fixture",
                prompt_version="prompt-v7", parsed=payload,
            )

    settings = make_settings(tmp_path, CORPUS_SRC, model_structured_output=True)
    app = create_app(settings, provider=MissingActionProvider())
    client = TestClient(app)
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    result = client.post(f"/inquiries/{inquiry['id']}/propose").json()
    assert result["inquiry"]["state"] == "HOLD"
    assert "NO_TICKET_ACTION" in {x["code"] for x in result["proposal"]["hold_reasons"]}
    assert all(x["event_type"] != "TICKET_CREATED" for x in result["events"])


def test_setting_default_off(monkeypatch) -> None:
    monkeypatch.delenv("MODEL_STRUCTURED_OUTPUT", raising=False)
    assert Settings.from_env().model_structured_output is False
    monkeypatch.setenv("MODEL_STRUCTURED_OUTPUT", "1")
    assert Settings.from_env().model_structured_output is True
