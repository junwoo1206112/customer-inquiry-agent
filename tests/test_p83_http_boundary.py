"""Product HTTP header observation is metadata-only and preserves timeout behavior."""

from __future__ import annotations

import json

import httpx
import pytest

from app.config import Settings
from app.corpus import load_corpus
from app.providers import ModelHttpBoundaryDiagnostic, OllamaProvider
from tests.conftest import CORPUS_SRC


class StalledBody(httpx.SyncByteStream):
    def __iter__(self):
        raise httpx.ReadTimeout("PRIVATE_BODY_OR_PROMPT")
        yield b""


@pytest.mark.parametrize("mode,expected_headers,expected_error", [
    ("before_headers", False, "MODEL_TIMEOUT"),
    ("after_headers", True, "MODEL_TIMEOUT"),
    ("success", True, None),
])
def test_chat_header_boundary(tmp_path, monkeypatch, mode, expected_headers, expected_error):
    real_client = httpx.Client

    def handler(request):
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "qwen2.5:3b", "digest": "test-digest"}]})
        assert request.url.path == "/api/chat"
        assert json.loads(request.content)["stream"] is False
        if mode == "before_headers":
            raise httpx.ReadTimeout("PRIVATE_REQUEST_OR_URL", request=request)
        if mode == "after_headers":
            return httpx.Response(200, stream=StalledBody())
        return httpx.Response(200, json={"message": {"content": "{}"}})

    def client_factory(**kwargs):
        assert kwargs["trust_env"] is False and kwargs["follow_redirects"] is False
        return real_client(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr("app.providers.httpx.Client", client_factory)
    settings = Settings(db_path=tmp_path / "app.db", corpus_dir=CORPUS_SRC,
                        model_http_boundary_diagnostics=True, model_phase_diagnostics=True)
    corpus = load_corpus(CORPUS_SRC)
    result = OllamaProvider(settings).propose(
        inquiry_id="test", inquiry_text="배송 조회", questions=["배송 조회"],
        hits=corpus.search("배송 조회", top_k=3), corpus=corpus,
    )
    record = result.http_boundary_diagnostic.to_record()
    assert result.error_code == expected_error
    assert record["chat_headers_observed"] is expected_headers
    assert (record["chat_headers_ms"] is not None) is expected_headers
    assert set(record) == {"schema_version", "request_mode", "chat_headers_observed", "chat_headers_ms"}
    assert "PRIVATE" not in json.dumps(record)
    assert result.phase_diagnostic.to_record()["chat_outcome"] == (
        "timeout" if expected_error else "response"
    )


def test_default_off_and_record_sanitization(tmp_path, monkeypatch):
    monkeypatch.delenv("MODEL_HTTP_BOUNDARY_DIAGNOSTICS", raising=False)
    assert Settings.from_env().model_http_boundary_diagnostics is False
    monkeypatch.setenv("MODEL_HTTP_BOUNDARY_DIAGNOSTICS", "1")
    assert Settings.from_env().model_http_boundary_diagnostics is True
    poisoned = ModelHttpBoundaryDiagnostic(chat_headers_observed=True, chat_headers_ms=float("nan"))
    assert poisoned.to_record()["chat_headers_observed"] is False
    assert poisoned.to_record()["chat_headers_ms"] is None
    invalid = ModelHttpBoundaryDiagnostic(chat_headers_observed=True, chat_headers_ms=True)
    assert invalid.to_record()["chat_headers_observed"] is False
