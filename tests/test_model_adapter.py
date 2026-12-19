from __future__ import annotations

import asyncio
import json
import os
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse

from app.config import Settings
from app.corpus import load_corpus
from app.providers import RETRY_PROMPT, OllamaProvider, build_messages
from tests.conftest import CORPUS_SRC, UvicornThread, free_port
from tests.helpers import valid_response

INQUIRY = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
DIGEST = "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b"


class OllamaState:
    def __init__(self) -> None:
        self.mode = "healthy"
        self.last_request: dict | None = None
        self.chat_count = 0


def build_fake_ollama(state: OllamaState) -> FastAPI:
    app = FastAPI()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.get("/api/tags")
    def tags():
        return {
            "models": [
                {
                    "name": "qwen2.5:3b",
                    "model": "qwen2.5:3b",
                    "digest": DIGEST,
                }
            ]
        }

    @app.post("/api/chat")
    async def chat(request: Request):
        state.chat_count += 1
        state.last_request = await request.json()
        if state.mode == "redirect":
            return RedirectResponse(url="http://example.com/evil", status_code=302)
        if state.mode == "error500":
            return JSONResponse(status_code=500, content={"error": "boom"})
        if state.mode == "timeout":
            await asyncio.sleep(1.0)
            return JSONResponse(content={"message": {"content": "{}"}})
        if state.mode == "invalid_json":
            return JSONResponse(content={"message": {"content": "이건 JSON이 아닙니다"}})
        if state.mode == "missing_content":
            return JSONResponse(content={"message": {}})
        response = valid_response(
            "faq-shipping-001", "tracking", category="shipping", question_text=INQUIRY
        )
        return JSONResponse(
            content={"model": "qwen2.5:3b", "message": {"content": json.dumps(response, ensure_ascii=False)}}
        )

    return app


@pytest.fixture
def fake_ollama():
    state = OllamaState()
    port = free_port()
    server = UvicornThread(build_fake_ollama(state), port)
    server.start()
    try:
        yield {"url": server.url, "state": state}
    finally:
        server.stop()


def make_provider(tmp_path: Path, url: str, **overrides) -> OllamaProvider:
    settings = Settings(
        db_path=tmp_path / "app.db",
        corpus_dir=CORPUS_SRC,
        model_provider="ollama",
        ollama_url=url,
        ollama_model="qwen2.5:3b",
        model_timeout_seconds=overrides.pop("model_timeout_seconds", 1.0),
        model_seed=42,
        prompt_version="prompt-v7",
        **overrides,
    )
    return OllamaProvider(settings)


def test_ci02_ollama_adapter_success_records_metadata_and_prompt(tmp_path: Path, fake_ollama) -> None:
    provider = make_provider(tmp_path, fake_ollama["url"])
    corpus = load_corpus(CORPUS_SRC)
    questions = [INQUIRY]
    hits = corpus.search(INQUIRY, top_k=5)
    result = provider.propose(
        inquiry_id="inq_test",
        inquiry_text=INQUIRY,
        questions=questions,
        hits=hits,
        corpus=corpus,
    )
    assert result.error_code is None
    assert result.parsed is not None
    assert result.parsed["category"] == "shipping"
    assert result.model_name == "qwen2.5:3b"
    assert result.model_digest == DIGEST
    assert result.prompt_version == "prompt-v7"
    assert result.call_id.startswith("ollama-")
    assert result.latency_ms >= 0
    request = fake_ollama["state"].last_request
    assert request["model"] == "qwen2.5:3b"
    assert request["stream"] is False
    assert request["format"] == "json"
    assert request["options"]["temperature"] == 0
    assert request["options"]["seed"] == 42
    system_message = request["messages"][0]["content"]
    user_message = request["messages"][1]["content"]
    assert "데이터" in system_message and "create_ticket" in system_message
    assert "[서버 분절 질문]" in user_message and "0." in user_message
    assert "[검색 문서" in user_message and "faq-shipping-001" in user_message
    assert "[문의 원문" in user_message
    assert fake_ollama["state"].chat_count == 1


def test_q2_retry_sends_fresh_complete_request_with_version(tmp_path: Path, fake_ollama) -> None:
    provider = make_provider(tmp_path, fake_ollama["url"])
    corpus = load_corpus(CORPUS_SRC)
    hits = corpus.search(INQUIRY, top_k=5)
    first = provider.propose(
        inquiry_id="inq_test", inquiry_text=INQUIRY, questions=[INQUIRY], hits=hits, corpus=corpus
    )
    second = provider.repropose_missing_action(
        inquiry_id="inq_test", inquiry_text=INQUIRY, questions=[INQUIRY], hits=hits, corpus=corpus
    )
    assert second.call_id != first.call_id
    assert second.prompt_version == "prompt-v7+action-retry-v1"
    assert second.model_digest == DIGEST
    messages = fake_ollama["state"].last_request["messages"]
    assert len(messages) == 3
    assert messages[1] == build_messages(inquiry_text=INQUIRY, questions=[INQUIRY], hits=hits)[1]
    assert messages[2] == {"role": "user", "content": RETRY_PROMPT}
    assert fake_ollama["state"].chat_count == 2


def test_ci02_ollama_adapter_error_modes(tmp_path: Path, fake_ollama) -> None:
    corpus = load_corpus(CORPUS_SRC)
    hits = corpus.search(INQUIRY, top_k=5)
    expectations = {
        "invalid_json": "MODEL_INVALID_JSON",
        "missing_content": "MODEL_INVALID_JSON",
        "error500": "MODEL_UNAVAILABLE",
        "redirect": "MODEL_UNAVAILABLE",
        "timeout": "MODEL_TIMEOUT",
    }
    for mode, error_code in expectations.items():
        fake_ollama["state"].mode = mode
        provider = make_provider(tmp_path / mode, fake_ollama["url"], model_timeout_seconds=0.15)
        result = provider.propose(
            inquiry_id="inq_test",
            inquiry_text=INQUIRY,
            questions=[INQUIRY],
            hits=hits,
            corpus=corpus,
        )
        assert result.error_code == error_code, mode
        assert result.parsed is None


def test_ci02_ollama_adapter_rejects_non_loopback_without_network(tmp_path: Path, monkeypatch) -> None:
    provider = make_provider(tmp_path, "http://example.com:11434")

    def fail_client(*args, **kwargs):
        raise AssertionError("network must not be attempted for non-loopback model URL")

    monkeypatch.setattr(httpx, "Client", fail_client)
    corpus = load_corpus(CORPUS_SRC)
    result = provider.propose(
        inquiry_id="inq_test",
        inquiry_text=INQUIRY,
        questions=[INQUIRY],
        hits=corpus.search(INQUIRY, top_k=5),
        corpus=corpus,
    )
    assert result.error_code == "MODEL_UNAVAILABLE"
    assert "loopback" in (result.error_detail or "")


def test_ci02_ollama_adapter_ignores_proxy_environment(tmp_path: Path, fake_ollama, monkeypatch) -> None:
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("ALL_PROXY", "http://127.0.0.1:1")
    provider = make_provider(tmp_path, fake_ollama["url"])
    corpus = load_corpus(CORPUS_SRC)
    result = provider.propose(
        inquiry_id="inq_test",
        inquiry_text=INQUIRY,
        questions=[INQUIRY],
        hits=corpus.search(INQUIRY, top_k=5),
        corpus=corpus,
    )
    assert result.error_code is None
    assert result.model_digest == DIGEST


def test_build_messages_delimiters() -> None:
    messages = build_messages(inquiry_text="질문?", questions=["질문?"], hits=[])
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"
    assert "(검색된 문서 없음)" in messages[1]["content"]


@pytest.mark.skipif(os.getenv("RUN_OLLAMA_TESTS") != "1", reason="set RUN_OLLAMA_TESTS=1 to call real local Ollama")
@pytest.mark.ollama
def test_real_local_ollama_call_smoke(tmp_path: Path) -> None:
    settings = Settings(
        db_path=tmp_path / "app.db",
        corpus_dir=CORPUS_SRC,
        model_provider="ollama",
        ollama_url="http://127.0.0.1:11434",
        ollama_model="qwen2.5:3b",
        model_timeout_seconds=120.0,
        model_seed=42,
        prompt_version="prompt-v7",
    )
    provider = OllamaProvider(settings)
    corpus = load_corpus(CORPUS_SRC)
    result = provider.propose(
        inquiry_id="inq_real_smoke",
        inquiry_text=INQUIRY,
        questions=[INQUIRY],
        hits=corpus.search(INQUIRY, top_k=5),
        corpus=corpus,
    )
    assert result.error_code is None, result.error_detail
    assert result.parsed is not None
    assert result.model_digest == DIGEST
    assert result.call_id.startswith("ollama-")
    assert result.latency_ms > 0
