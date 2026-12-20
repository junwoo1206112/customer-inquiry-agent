"""P7 read-wait candidate applies only to multi-question model calls."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.corpus import load_corpus
from app.main import create_app
from app.providers import OllamaProvider, effective_model_read_timeout
from tests.conftest import CORPUS_SRC, UvicornThread, free_port, make_settings
from tests.test_model_adapter import INQUIRY, OllamaState, build_fake_ollama


@pytest.fixture
def fake_ollama():
    state = OllamaState()
    server = UvicornThread(build_fake_ollama(state), free_port())
    server.start()
    try:
        yield {"url": server.url, "state": state}
    finally:
        server.stop()


def test_read_wait_selection_and_default(monkeypatch) -> None:
    assert effective_model_read_timeout(["one"], normal_seconds=120, multi_seconds=25) == 120
    assert effective_model_read_timeout(["one", "two"], normal_seconds=120, multi_seconds=25) == 25
    assert effective_model_read_timeout(["one", "two"], normal_seconds=120, multi_seconds=None) == 120
    assert effective_model_read_timeout(["one", "two"], normal_seconds=15, multi_seconds=25, retry=True) == 15
    monkeypatch.delenv("MODEL_MULTI_READ_TIMEOUT_SECONDS", raising=False)
    assert Settings.from_env().model_multi_read_timeout_seconds is None
    monkeypatch.setenv("MODEL_MULTI_READ_TIMEOUT_SECONDS", "25")
    assert Settings.from_env().model_multi_read_timeout_seconds == 25


def test_multi_question_read_timeout_holds_and_cannot_be_approved(tmp_path, fake_ollama) -> None:
    fake_ollama["state"].mode = "timeout"
    settings = make_settings(
        tmp_path, CORPUS_SRC, ollama_url=fake_ollama["url"], model_provider="ollama",
        model_timeout_seconds=2.0, model_multi_read_timeout_seconds=0.05,
    )
    client = TestClient(create_app(settings, provider=OllamaProvider(settings)))
    text = INQUIRY + " 영수증은 어디에서 확인하나요?"
    inquiry = client.post("/inquiries", json={"text": text, "synthetic": True}).json()
    proposed = client.post(f"/inquiries/{inquiry['id']}/propose").json()
    assert proposed["inquiry"]["state"] == "HOLD"
    assert "MODEL_TIMEOUT" in {x["code"] for x in proposed["proposal"]["hold_reasons"]}
    assert proposed["proposal"]["payload"] is None
    review = client.post(
        f"/inquiries/{inquiry['id']}/review",
        json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
        headers={"X-Reviewer-Token": settings.reviewer_token},
    )
    assert review.status_code == 409
    assert not any(event["event_type"] == "TICKET_CREATED" for event in proposed["events"])


def test_candidate_call_uses_multi_read_timeout(tmp_path, fake_ollama) -> None:
    fake_ollama["state"].mode = "timeout"
    settings = make_settings(
        tmp_path, CORPUS_SRC, ollama_url=fake_ollama["url"], model_provider="ollama",
        model_timeout_seconds=2.0, model_multi_read_timeout_seconds=0.05,
    )
    corpus = load_corpus(CORPUS_SRC)
    result = OllamaProvider(settings).propose(
        inquiry_id="p7-test", inquiry_text=INQUIRY,
        questions=[INQUIRY, "영수증은 어디에서 확인하나요?"],
        hits=corpus.search(INQUIRY, top_k=3), corpus=corpus,
    )
    assert result.error_code == "MODEL_TIMEOUT"
    assert result.parsed is None
    assert result.latency_ms < 1000
