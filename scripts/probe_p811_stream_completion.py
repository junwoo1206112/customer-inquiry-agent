"""Observe one bounded synthetic Ollama stream without persisting model text."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.corpus import load_corpus  # noqa: E402
from app.evaluate import _fetch_ollama_digest, code_sha, git_sha, load_split, manifest_host  # noqa: E402
from app.providers import build_messages, prompt_content_sha256, select_response_format  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.safe_http import validate_loopback_url  # noqa: E402
from app.text import split_questions  # noqa: E402

LIMIT_SECONDS = 45.0
MAX_CONTENT_BYTES = 65536


def is_complete_json_object(content: str) -> bool:
    """Accept exactly one complete object, allowing surrounding whitespace only."""
    try:
        stripped = content.lstrip()
        parsed, end = json.JSONDecoder().raw_decode(stripped)
        return isinstance(parsed, dict) and not stripped[end:].strip()
    except (ValueError, TypeError):
        return False


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/p811-stream-completion.json")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists; choose a new path")
    dataset = ROOT / "fixtures/datasets_p82"
    case = next(row for row in load_split(dataset, "dev") if row["id"] == "dev-021")
    if case.get("synthetic") is not True:
        raise RuntimeError("locked case is not synthetic")
    corpus = load_corpus(ROOT / "fixtures/corpus")
    questions = split_questions(case["text"])
    hits, strategy = select_retrieval_hits(corpus, case["text"], questions,
                                           focused=True, top_k=3)
    if strategy != "question-top1-v1" or tuple(hit.section_id for hit in hits) != ("tracking", "delay"):
        raise RuntimeError("locked retrieval snapshot changed")
    response_format, _, _ = select_response_format(questions, hits, structured_output=False)
    settings = Settings.from_env()
    if settings.ollama_model != "qwen2.5:3b":
        raise RuntimeError("locked model name changed")
    base = validate_loopback_url(settings.ollama_url).normalized_base
    digest = _fetch_ollama_digest(settings)
    payload = {
        "model": "qwen2.5:3b",
        "messages": build_messages(inquiry_text=case["text"], questions=questions,
                                   hits=hits, grounded_draft=False),
        "stream": True, "format": response_format,
        "options": {"temperature": 0, "seed": 42, "num_ctx": 4096},
    }
    record = {
        "schema_version": 1,
        "purpose": "P8.11 one-call streaming boundary diagnosis, not product or P9 evidence",
        "case_id": "dev-021", "model": payload["model"], "model_digest": digest,
        "git_sha": git_sha(), "code_sha": code_sha(), "host": manifest_host(),
        "dataset_sha256": hashlib.sha256((dataset / "dev.jsonl").read_bytes()).hexdigest(),
        "corpus_fingerprint": corpus.fingerprint,
        "prompt_content_sha256": prompt_content_sha256(False, include_grounded=False),
        "retrieval_strategy": strategy, "sections": [hit.section_id for hit in hits],
        "seed": 42, "temperature": 0, "num_ctx": 4096, "num_predict": None,
        "wall_read_limit_seconds": LIMIT_SECONDS, "max_content_bytes": MAX_CONTENT_BYTES,
        "http_status": None, "first_event_ms": None, "first_content_ms": None,
        "first_object_open_ms": None, "first_complete_json_ms": None,
        "done_ms": None, "done_reason": None, "eval_count": None,
        "event_count": 0, "content_characters": 0, "whitespace_characters": 0,
        "elapsed_ms": None, "error_kind": None,
    }
    content = ""
    started = time.monotonic()
    def elapsed() -> float:
        return round((time.monotonic() - started) * 1000, 2)
    try:
        with (httpx.Client(trust_env=False, follow_redirects=False,
                           timeout=httpx.Timeout(LIMIT_SECONDS)) as client,
              client.stream("POST", base + "/api/chat", json=payload) as response):
            record["http_status"] = response.status_code
            if response.status_code != 200:
                record["error_kind"] = "http_status"
            else:
                for line in response.iter_lines():
                    if elapsed() >= LIMIT_SECONDS * 1000:
                        record["error_kind"] = "wall_limit"
                        break
                    if not line:
                        continue
                    if len(line.encode("utf-8")) > MAX_CONTENT_BYTES:
                        record["error_kind"] = "event_size_limit"
                        break
                    event = json.loads(line)
                    if not isinstance(event, dict):
                        record["error_kind"] = "invalid_event"
                        break
                    if record["first_event_ms"] is None:
                        record["first_event_ms"] = elapsed()
                    record["event_count"] += 1
                    message = event.get("message")
                    part = message.get("content") if isinstance(message, dict) else None
                    if isinstance(part, str) and part:
                        if record["first_content_ms"] is None:
                            record["first_content_ms"] = elapsed()
                        content += part
                        record["content_characters"] += len(part)
                        record["whitespace_characters"] += sum(ch.isspace() for ch in part)
                        if len(content.encode("utf-8")) > MAX_CONTENT_BYTES:
                            record["error_kind"] = "content_size_limit"
                            break
                        if record["first_object_open_ms"] is None and "{" in content:
                            record["first_object_open_ms"] = elapsed()
                        if record["first_complete_json_ms"] is None and is_complete_json_object(content):
                            record["first_complete_json_ms"] = elapsed()
                    if event.get("done") is True:
                        record["done_ms"] = elapsed()
                        record["done_reason"] = event.get("done_reason") if isinstance(event.get("done_reason"), str) else None
                        record["eval_count"] = event.get("eval_count") if type(event.get("eval_count")) is int else None
                        break
    except httpx.TimeoutException:
        record["error_kind"] = "read_timeout"
    except (httpx.HTTPError, ValueError, TypeError):
        record["error_kind"] = "transport_or_invalid_event"
    record["elapsed_ms"] = elapsed()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in (
        "first_event_ms", "first_content_ms", "first_complete_json_ms",
        "done_ms", "done_reason", "eval_count", "elapsed_ms", "error_kind")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
