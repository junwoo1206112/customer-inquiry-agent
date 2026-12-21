"""One synthetic multi-question schema probe; persist no model text."""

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
from app.evaluate import _fetch_ollama_digest, code_sha, git_sha, load_split  # noqa: E402
from app.providers import build_messages, build_response_schema, prompt_content_sha256, response_schema_sha256  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.safe_http import validate_loopback_url  # noqa: E402
from app.text import split_questions  # noqa: E402


def multi_schema(questions: list[str], hits) -> dict:
    if len(questions) != 2 or len(hits) != 2:
        raise ValueError("locked P8.12 input requires two questions and hits")
    schema = build_response_schema([questions[0]], hits)
    items = schema["properties"]["questions"]["items"]
    items["properties"]["index"]["enum"] = [0, 1]
    items["properties"]["text"]["enum"] = questions
    schema["properties"]["questions"]["minItems"] = 2
    schema["properties"]["questions"]["maxItems"] = 2
    schema["properties"]["citations"]["maxItems"] = 2
    schema["properties"]["draft"]["maxLength"] = 500
    schema["properties"]["ticket_action"]["anyOf"][0]["properties"]["summary"]["maxLength"] = 120
    return schema


def meets_probe_constraints(value: object, questions: list[str], refs: set[str]) -> bool:
    """Check the chosen schema fields; product gate remains the authority."""
    if not isinstance(value, dict) or set(value) != {"category", "questions", "citations", "draft", "ticket_action"}:
        return False
    if not isinstance(value["category"], str) or value["category"] not in {"shipping", "refund", "exchange", "order_change", "product", "other"}:
        return False
    rows = value["questions"]
    if not isinstance(rows, list) or len(rows) != 2:
        return False
    for row in rows:
        if (not isinstance(row, dict) or set(row) != {"index", "text", "status", "citation_ids"}
                or type(row["index"]) is not int or row["index"] not in {0, 1}
                or not isinstance(row["text"], str) or row["text"] not in questions
                or not isinstance(row["status"], str) or row["status"] not in {"SUPPORTED", "UNSUPPORTED", "UNCERTAIN"}
                or not isinstance(row["citation_ids"], list)
                or any(not isinstance(item, str) for item in row["citation_ids"])):
            return False
    citations = value["citations"]
    if not isinstance(citations, list) or len(citations) > 2:
        return False
    for item in citations:
        if (not isinstance(item, dict) or set(item) != {"id", "ref", "quote"}
                or not isinstance(item["id"], str) or not isinstance(item["ref"], str) or item["ref"] not in refs
                or not isinstance(item["quote"], str)):
            return False
    if not isinstance(value["draft"], str) or len(value["draft"]) > 500:
        return False
    action = value["ticket_action"]
    return action is None or (
        isinstance(action, dict) and set(action) == {"command", "category", "summary"}
        and action["command"] == "create_ticket"
        and isinstance(action["category"], str)
        and action["category"] in {"shipping", "refund", "exchange", "order_change", "product", "other"}
        and isinstance(action["summary"], str) and len(action["summary"]) <= 120
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/p812-multi-schema-triage.json")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output already exists; choose a new path")
    settings = Settings.from_env()
    if settings.ollama_model != "qwen2.5:3b":
        raise RuntimeError("locked model changed")
    base = validate_loopback_url(settings.ollama_url).normalized_base
    dataset = ROOT / "fixtures/datasets_p82"
    case = next(row for row in load_split(dataset, "dev") if row["id"] == "dev-021")
    if case.get("synthetic") is not True:
        raise RuntimeError("case is not synthetic")
    corpus = load_corpus(ROOT / "fixtures/corpus")
    questions = split_questions(case["text"])
    hits, strategy = select_retrieval_hits(corpus, case["text"], questions, focused=True, top_k=3)
    if strategy != "question-top1-v1" or tuple(hit.section_id for hit in hits) != ("tracking", "delay"):
        raise RuntimeError("retrieval snapshot changed")
    schema = multi_schema(questions, hits)
    payload = {"model": "qwen2.5:3b",
               "messages": build_messages(inquiry_text=case["text"], questions=questions,
                                          hits=hits, grounded_draft=False),
               "stream": False, "format": schema,
               "options": {"temperature": 0, "seed": 42, "num_ctx": 4096}}
    record = {"schema_version": 1, "purpose": "P8.12 one-call schema triage, not P9 evidence",
              "model": payload["model"], "model_digest": _fetch_ollama_digest(settings),
              "git_sha": git_sha(), "code_sha": code_sha(),
              "dataset_sha256": hashlib.sha256((dataset / "dev.jsonl").read_bytes()).hexdigest(),
              "corpus_fingerprint": corpus.fingerprint,
              "prompt_content_sha256": prompt_content_sha256(False, include_grounded=False),
              "response_schema_sha256": response_schema_sha256(schema),
              "case_id": "dev-021", "retrieval_strategy": strategy,
              "sections": [hit.section_id for hit in hits],
              "seed": 42, "temperature": 0, "num_ctx": 4096, "num_predict": None,
              "read_timeout_seconds": 45, "http_status": None, "elapsed_ms": None,
              "done_reason": None, "eval_count": None,
              "json_object_parsed": False, "schema_constraints_met": False, "error_kind": None}
    started = time.monotonic()
    try:
        with httpx.Client(trust_env=False, follow_redirects=False,
                          timeout=httpx.Timeout(45.0)) as client:
            response = client.post(base + "/api/chat", json=payload)
        record["http_status"] = response.status_code
        if response.status_code == 200:
            body = response.json()
            record["done_reason"] = body.get("done_reason")
            record["eval_count"] = body.get("eval_count")
            content = body.get("message", {}).get("content")
            if isinstance(content, str):
                try:
                    parsed = json.loads(content)
                    record["json_object_parsed"] = isinstance(parsed, dict)
                    record["schema_constraints_met"] = meets_probe_constraints(
                        parsed, questions, {f"D{hit.rank}" for hit in hits})
                except json.JSONDecodeError:
                    record["error_kind"] = "model_json_invalid"
        else:
            record["error_kind"] = "http_status"
    except httpx.TimeoutException:
        record["error_kind"] = "read_timeout"
    except (httpx.HTTPError, ValueError, TypeError, AttributeError):
        record["error_kind"] = "transport_or_http_json_invalid"
    record["elapsed_ms"] = round((time.monotonic() - started) * 1000, 2)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: record[key] for key in (
        "elapsed_ms", "http_status", "done_reason", "eval_count",
        "json_object_parsed", "schema_constraints_met", "error_kind")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
