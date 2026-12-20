from __future__ import annotations

import json
import time

import pytest

from scripts import diagnose_p7_stalls as diagnosis
from scripts.diagnose_p7_stalls import _sanitize, dev_case, run_bounded


def fake_sensitive_probe(case_id: str) -> dict:
    return {"case_id": case_id, "first_chunk_ms": 3, "chunk_count": 2,
            "character_count": 12, "done": True, "done_stats": {"eval_count": 9, "secret": "token"},
            "elapsed_ms": 4, "error": None, "text": "private prompt", "password": "secret"}


def sleeping_probe(case_id: str) -> dict:
    time.sleep(5)
    return fake_sensitive_probe(case_id)


def test_original_dev_multi_question_only():
    assert dev_case("dev-017")["question_count"] == 2
    for case_id in ("dev-001", "hold-017", "dev-999"):
        with pytest.raises(ValueError):
            dev_case(case_id)


def test_child_result_redacts_text_and_stats():
    result = run_bounded("dev-017", probe=fake_sensitive_probe, limit_seconds=2)
    encoded = json.dumps(result)
    assert result["chunk_count"] == 2
    assert result["done_stats"] == {"eval_count": 9}
    assert result["first_chunk_ms"] == 3
    assert "private prompt" not in encoded
    assert "password" not in encoded
    assert "secret" not in encoded


def test_parent_terminates_stalled_worker():
    start = time.monotonic()
    result = run_bounded("dev-017", probe=sleeping_probe, limit_seconds=0.15)
    assert result["error"] == "PARENT_TIMEOUT"
    assert result["done"] is False
    assert time.monotonic() - start < 3


def test_sanitizer_rejects_unexpected_metadata():
    result = _sanitize("dev-017", {"first_chunk_ms": "raw", "chunk_count": True,
                                   "character_count": -1, "done_stats": {"eval_count": "9"},
                                   "error": "secret", "content": "raw text"}, 10)
    assert result["first_chunk_ms"] is None
    assert result["chunk_count"] == 0
    assert result["done_stats"] == {}
    assert result["error"] == "WORKER_ERROR"
    assert "raw text" not in json.dumps(result)


def test_stream_probe_counts_content_without_returning_it(monkeypatch):
    secret = "PRIVATE_OUTPUT"

    class FakeResponse:
        status_code = 200

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def iter_lines(self):
            yield json.dumps({"message": {"content": ""}, "done": False})
            yield json.dumps({"message": {"content": secret}, "done": False})
            yield json.dumps({"message": {"content": "!"}, "done": True,
                              "eval_count": 4, "eval_duration": 100, "prompt": secret})

    class FakeClient:
        def __init__(self, **kwargs):
            assert kwargs["trust_env"] is False
            assert kwargs["follow_redirects"] is False

        def __enter__(self):
            return self

        def __exit__(self, *_):
            return None

        def stream(self, method, url, *, json):
            assert method == "POST" and url.endswith("/api/chat")
            assert json["stream"] is True and json["format"] == "json"
            return FakeResponse()

    monkeypatch.setattr(diagnosis.httpx, "Client", FakeClient)
    result = diagnosis.probe_stream("dev-017")
    assert result["done"] is True
    assert result["chunk_count"] == 3
    assert result["character_count"] == len(secret) + 1
    assert result["first_content_ms"] is not None
    assert result["first_content_ms"] >= result["first_chunk_ms"]
    assert result["done_stats"] == {"eval_count": 4, "eval_duration": 100}
    assert secret not in json.dumps(result)
