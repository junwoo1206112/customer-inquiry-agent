"""One synthetic, content-free Ollama generation-bound triage call."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import load_split  # noqa: E402
from app.providers import build_messages, select_response_format  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402


def main() -> None:
    case = next(item for item in load_split(ROOT / "fixtures/datasets_p82", "dev")
                if item["id"] == "dev-021")
    corpus = load_corpus(ROOT / "fixtures/corpus")
    questions = split_questions(case["text"])
    hits, strategy = select_retrieval_hits(corpus, case["text"], questions,
                                           focused=True, top_k=3)
    if strategy != "question-top1-v1" or tuple(hit.section_id for hit in hits) != ("tracking", "delay"):
        raise RuntimeError("locked synthetic retrieval snapshot changed")
    response_format, _, _ = select_response_format(questions, hits, structured_output=False)
    payload = {
        "model": "qwen2.5:3b",
        "messages": build_messages(inquiry_text=case["text"], questions=questions,
                                   hits=hits, grounded_draft=False),
        "stream": False,
        "format": response_format,
        "options": {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 768},
    }
    started = time.perf_counter()
    record = {
        "schema_version": 1,
        "purpose": "P8.10 one-call diagnostic, not product or P9 evidence",
        "case_id": "dev-021", "retrieval_strategy": strategy,
        "sections": [hit.section_id for hit in hits],
        "model": payload["model"], "seed": 42, "num_predict": 768,
        "read_timeout_seconds": 45,
        "response_observed": False, "elapsed_ms": None,
        "http_status": None, "done_reason": None, "eval_count": None,
        "json_object_parsed": False, "error_kind": None,
    }
    try:
        with httpx.Client(trust_env=False, follow_redirects=False,
                          timeout=httpx.Timeout(45.0)) as client:
            response = client.post("http://127.0.0.1:11434/api/chat", json=payload)
        record["response_observed"] = True
        record["http_status"] = response.status_code
        if response.status_code == 200:
            body = response.json()
            record["done_reason"] = body.get("done_reason")
            record["eval_count"] = body.get("eval_count")
            content = body.get("message", {}).get("content")
            if isinstance(content, str):
                parsed = json.loads(content)
                record["json_object_parsed"] = isinstance(parsed, dict)
    except httpx.TimeoutException:
        record["error_kind"] = "timeout"
    except (httpx.HTTPError, ValueError, TypeError, KeyError, AttributeError):
        record["error_kind"] = "transport_or_parse"
    record["elapsed_ms"] = round((time.perf_counter() - started) * 1000, 2)
    output = ROOT / "evidence/p810-bounded-generation-triage.json"
    output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    main()
