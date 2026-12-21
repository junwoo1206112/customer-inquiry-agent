"""P8.1 metadata must identify observable boundaries without exposing content."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.corpus import load_corpus
from app.main import create_app
from app.providers import ModelPhaseDiagnostic, OllamaProvider
from tests.conftest import CORPUS_SRC, UvicornThread, free_port, make_settings
from tests.test_model_adapter import DIGEST, INQUIRY, OllamaState, build_fake_ollama

REAL_CLIENT = httpx.Client


def _provider(tmp_path: Path, monkeypatch, handler, *, enabled=True, max_bytes=128 * 1024):
    def client_factory(**kwargs):
        assert kwargs["trust_env"] is False and kwargs["follow_redirects"] is False
        return REAL_CLIENT(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr("app.providers.httpx.Client", client_factory)
    settings = Settings(db_path=tmp_path / "app.db", corpus_dir=CORPUS_SRC,
                        ollama_url="http://127.0.0.1:11434", model_phase_diagnostics=enabled,
                        max_http_response_bytes=max_bytes)
    provider = OllamaProvider(settings)
    corpus = load_corpus(CORPUS_SRC)
    result = provider.propose(inquiry_id="inq-test", inquiry_text=INQUIRY,
                              questions=[INQUIRY], hits=corpus.search(INQUIRY, top_k=3), corpus=corpus)
    return result


def _tags():
    return httpx.Response(200, json={"models": [{"name": "qwen2.5:3b", "digest": DIGEST}]})


def _chat(content: str = '{}'):
    return httpx.Response(200, json={"message": {"content": content}})


@pytest.mark.parametrize("kind,exception", [
    ("connect", httpx.ConnectTimeout), ("write", httpx.WriteTimeout),
    ("read", httpx.ReadTimeout), ("pool", httpx.PoolTimeout),
])
def test_chat_timeout_subclass_is_diagnostic_only(tmp_path, monkeypatch, kind, exception):
    def handler(request):
        if request.url.path == "/api/tags":
            return _tags()
        assert json.loads(request.content)["stream"] is False
        raise exception("SENSITIVE_EXCEPTION_MESSAGE", request=request)

    result = _provider(tmp_path, monkeypatch, handler)
    record = result.phase_diagnostic.to_record()
    assert result.error_code == "MODEL_TIMEOUT" and result.parsed is None
    assert record["last_boundary"] == "chat_request"
    assert record["digest_outcome"] == "verified"
    assert record["chat_outcome"] == "timeout"
    assert record["chat_timeout_kind"] == kind
    assert record["parse_ms"] is None and record["parse_outcome"] == "not_started"
    assert record["chat_ms"] is not None
    assert "SENSITIVE" not in json.dumps(record)


def test_chat_transport_error_keeps_unavailable_code(tmp_path, monkeypatch):
    def handler(request):
        if request.url.path == "/api/tags":
            return _tags()
        raise httpx.ConnectError("SENSITIVE_TRANSPORT", request=request)

    result = _provider(tmp_path, monkeypatch, handler)
    record = result.phase_diagnostic.to_record()
    assert result.error_code == "MODEL_UNAVAILABLE"
    assert record["last_boundary"] == "chat_request"
    assert record["chat_outcome"] == "transport_error"
    assert "SENSITIVE" not in json.dumps(record)


@pytest.mark.parametrize("tags_mode,expected", [
    ("timeout", "timeout"), ("bad_json", "invalid_response"),
    ("status", "unverified"), ("transport", "transport_error"),
])
def test_digest_failure_is_distinct_and_chat_continues(tmp_path, monkeypatch, tags_mode, expected):
    def handler(request):
        if request.url.path == "/api/tags":
            if tags_mode == "timeout":
                raise httpx.ReadTimeout("SENSITIVE_DIGEST", request=request)
            if tags_mode == "bad_json":
                return httpx.Response(200, content=b"not-json")
            if tags_mode == "transport":
                raise httpx.ConnectError("SENSITIVE_DIGEST", request=request)
            return httpx.Response(503)
        return _chat()

    result = _provider(tmp_path, monkeypatch, handler)
    record = result.phase_diagnostic.to_record()
    assert result.error_code is None and result.model_digest == "unverified"
    assert record["digest_outcome"] == expected
    assert record["digest_timeout_kind"] == ("read" if tags_mode == "timeout" else None)
    assert record["chat_outcome"] == "response" and record["parse_outcome"] == "ok"
    assert record["last_boundary"] == "complete"


@pytest.mark.parametrize("mode,chat_outcome,parse_outcome,error_code", [
    ("redirect", "redirect", "not_started", "MODEL_UNAVAILABLE"),
    ("status", "http_status", "not_started", "MODEL_UNAVAILABLE"),
    ("large", "response_too_large", "not_started", "MODEL_UNAVAILABLE"),
    ("http_json", "response", "http_json_invalid", "MODEL_UNAVAILABLE"),
    ("missing_content", "response", "missing_content", "MODEL_INVALID_JSON"),
    ("model_json", "response", "model_json_invalid", "MODEL_INVALID_JSON"),
])
def test_response_and_parse_stages_preserve_error_codes(tmp_path, monkeypatch, mode, chat_outcome, parse_outcome, error_code):
    def handler(request):
        if request.url.path == "/api/tags":
            return _tags()
        if mode == "redirect":
            return httpx.Response(302, headers={"Location": "http://example.com/secret"})
        if mode == "status":
            return httpx.Response(500, json={"secret": "SENSITIVE"})
        if mode == "large":
            return httpx.Response(200, content=b"x" * 512)
        if mode == "http_json":
            return httpx.Response(200, content=b"SENSITIVE")
        if mode == "missing_content":
            return httpx.Response(200, json={"message": {}})
        return _chat("SENSITIVE_MODEL_OUTPUT")

    result = _provider(tmp_path, monkeypatch, handler, max_bytes=300 if mode == "large" else 128 * 1024)
    record = result.phase_diagnostic.to_record()
    assert result.error_code == error_code
    assert record["chat_outcome"] == chat_outcome
    assert record["parse_outcome"] == parse_outcome
    assert "SENSITIVE" not in json.dumps(record)


def test_success_default_off_and_allowlist_sanitization(tmp_path, monkeypatch):
    def handler(request):
        return _tags() if request.url.path == "/api/tags" else _chat()

    off = _provider(tmp_path, monkeypatch, handler, enabled=False)
    assert off.error_code is None and off.phase_diagnostic is None
    on = _provider(tmp_path, monkeypatch, handler)
    record = on.phase_diagnostic.to_record()
    assert set(record) == {"schema_version", "request_mode", "last_boundary", "digest_outcome",
                           "digest_timeout_kind", "digest_ms", "chat_outcome", "chat_timeout_kind",
                           "chat_ms", "parse_outcome", "parse_ms", "read_timeout_seconds"}
    assert record["last_boundary"] == "complete" and record["request_mode"] == "nonstream"
    assert record["digest_ms"] is not None and record["chat_ms"] is not None
    assert record["parse_ms"] is not None
    poisoned = ModelPhaseDiagnostic(last_boundary="PRIVATE_PROMPT", digest_outcome="PRIVATE_TOKEN",
                                    digest_timeout_kind="PRIVATE_URL", digest_ms=float("nan"),
                                    chat_outcome="PRIVATE_OUTPUT", chat_timeout_kind="PRIVATE_HEADER",
                                    chat_ms=-5, parse_outcome="PRIVATE_TEXT", parse_ms=1e20,
                                    read_timeout_seconds=120)
    assert "PRIVATE" not in json.dumps(poisoned.to_record())
    assert poisoned.to_record()["digest_ms"] is None


def test_diagnostic_setting_and_blocked_target(tmp_path, monkeypatch):
    monkeypatch.delenv("MODEL_PHASE_DIAGNOSTICS", raising=False)
    assert Settings.from_env().model_phase_diagnostics is False
    monkeypatch.setenv("MODEL_PHASE_DIAGNOSTICS", "1")
    assert Settings.from_env().model_phase_diagnostics is True
    provider = OllamaProvider(Settings(db_path=tmp_path / "app.db", corpus_dir=CORPUS_SRC,
                                       ollama_url="http://example.com:11434", model_phase_diagnostics=True))
    corpus = load_corpus(CORPUS_SRC)
    result = provider.propose(inquiry_id="inq-test", inquiry_text=INQUIRY,
                              questions=[INQUIRY], hits=corpus.search(INQUIRY, top_k=3), corpus=corpus)
    assert result.error_code == "MODEL_UNAVAILABLE"
    record = result.phase_diagnostic.to_record()
    assert record["last_boundary"] == "target_validation"
    assert record["digest_outcome"] == record["chat_outcome"] == "not_started"


def test_timeout_event_is_content_free_and_cannot_post(tmp_path, sandbox_server):
    state = OllamaState()
    state.mode = "timeout"
    server = UvicornThread(build_fake_ollama(state), free_port())
    server.start()
    try:
        settings = make_settings(tmp_path, CORPUS_SRC, ollama_url=server.url, model_provider="ollama",
                                 model_timeout_seconds=1, model_multi_read_timeout_seconds=0.05,
                                 model_phase_diagnostics=True, model_http_boundary_diagnostics=True,
                                 sandbox_url=sandbox_server["url"],
                                 sandbox_token=sandbox_server["token"])
        client = TestClient(create_app(settings, provider=OllamaProvider(settings)))
        text = INQUIRY + " 영수증은 어디에서 확인하나요?"
        inquiry = client.post("/inquiries", json={"text": text, "synthetic": True}).json()
        proposed = client.post(f"/inquiries/{inquiry['id']}/propose").json()
        assert proposed["inquiry"]["state"] == "HOLD"
        assert proposed["proposal"]["payload"] is None
        attempts = next(item["payload"]["model_attempts"] for item in proposed["events"]
                        if item["event_type"] == "PROPOSAL_CREATED")
        record = attempts[0]["phase_diagnostic"]
        boundary = attempts[0]["http_boundary_diagnostic"]
        assert set(boundary) == {"schema_version", "request_mode", "chat_headers_observed", "chat_headers_ms"}
        assert boundary["chat_headers_observed"] is False
        assert record["request_mode"] == "nonstream"
        assert record["chat_outcome"] == "timeout" and record["chat_timeout_kind"] == "read"
        assert "영수증" not in json.dumps(record, ensure_ascii=False)
        review = client.post(f"/inquiries/{inquiry['id']}/review",
                             json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
                             headers={"X-Reviewer-Token": settings.reviewer_token})
        assert review.status_code == 409
        with sqlite3.connect(sandbox_server["db_path"]) as conn:
            assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0
    finally:
        server.stop()


def test_p81_run_audit_rejects_extra_diagnostic_field(tmp_path):
    from scripts.validate_p81_run import validate

    source = Path(__file__).resolve().parents[1] / "evidence/runs/p81-dev-phase-observation"
    for name in ("manifest.json", "summary.json", "cases.jsonl"):
        (tmp_path / name).write_bytes((source / name).read_bytes())
    assert validate(tmp_path)["chat_timeout_kinds"] == {"read": 2}
    rows = (tmp_path / "cases.jsonl").read_text(encoding="utf-8").splitlines()
    changed = json.loads(rows[0])
    changed["model_attempts"][0]["phase_diagnostic"]["secret"] = "do-not-emit"
    rows[0] = json.dumps(changed, ensure_ascii=False)
    (tmp_path / "cases.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="allowlist"):
        validate(tmp_path)
