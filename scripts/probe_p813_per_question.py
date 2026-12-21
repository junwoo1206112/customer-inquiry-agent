"""Probe two independent synthetic question calls without persisting model text."""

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
from app.safe_http import validate_loopback_url  # noqa: E402
from app.text import split_questions  # noqa: E402


def single_response_shape(value: object, question: str, ref: str) -> bool:
    if not isinstance(value, dict) or set(value) != {"category", "questions", "citations", "draft", "ticket_action"}:
        return False
    if not isinstance(value["category"], str) or value["category"] not in {"shipping", "refund", "exchange", "order_change", "product", "other"}:
        return False
    rows = value["questions"]
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        return False
    row = rows[0]
    if (set(row) != {"index", "text", "status", "citation_ids"} or type(row["index"]) is not int
            or row["index"] != 0 or row["text"] != question
            or not isinstance(row["status"], str)
            or row["status"] not in {"SUPPORTED", "UNSUPPORTED", "UNCERTAIN"}
            or not isinstance(row["citation_ids"], list)
            or any(not isinstance(item, str) for item in row["citation_ids"])):
        return False
    citations = value["citations"]
    return (isinstance(citations, list) and len(citations) <= 1
            and all(isinstance(item, dict) and set(item) == {"id", "ref", "quote"}
                    and isinstance(item["id"], str)
                    and item["ref"] == ref and isinstance(item["quote"], str)
                    for item in citations)
            and isinstance(value["draft"], str)
            and (value["ticket_action"] is None or (
                isinstance(value["ticket_action"], dict)
                and set(value["ticket_action"]) == {"command", "category", "summary"}
                and value["ticket_action"]["command"] == "create_ticket"
                and value["ticket_action"]["category"] == value["category"]
                and isinstance(value["ticket_action"]["summary"], str))))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence/p813-per-question-triage.json")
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
        raise RuntimeError("locked case is not synthetic")
    corpus = load_corpus(ROOT / "fixtures/corpus")
    questions = split_questions(case["text"])
    if len(questions) != 2:
        raise RuntimeError("locked case question count changed")
    record = {"schema_version": 1, "purpose": "P8.13 independent question triage, not product or P9 evidence",
              "git_sha": git_sha(), "code_sha": code_sha(), "model": settings.ollama_model,
              "model_digest": _fetch_ollama_digest(settings),
              "dataset_sha256": hashlib.sha256((dataset / "dev.jsonl").read_bytes()).hexdigest(),
              "corpus_fingerprint": corpus.fingerprint,
              "prompt_content_sha256": prompt_content_sha256(False, include_grounded=False),
              "case_id": "dev-021", "seed": 42, "temperature": 0,
              "num_ctx": 4096, "num_predict": None, "read_timeout_seconds_per_question": 45,
              "calls": [], "both_complete": False}
    for index, question in enumerate(questions):
        hits = corpus.search(question, top_k=1)
        if len(hits) != 1 or hits[0].section_id != ("tracking", "delay")[index]:
            raise RuntimeError("locked question hit changed")
        schema = build_response_schema([question], hits)
        body = {"model": settings.ollama_model,
                "messages": build_messages(inquiry_text=question, questions=[question], hits=hits,
                                           grounded_draft=False),
                "stream": False, "format": schema,
                "options": {"temperature": 0, "seed": 42, "num_ctx": 4096}}
        item = {"question_index": index, "section_id": hits[0].section_id,
                "response_schema_sha256": response_schema_sha256(schema),
                "elapsed_ms": None, "http_status": None, "done_reason": None,
                "eval_count": None, "json_object_parsed": False,
                "single_response_shape_valid": False, "error_kind": None}
        started = time.monotonic()
        try:
            with httpx.Client(trust_env=False, follow_redirects=False,
                              timeout=httpx.Timeout(45.0)) as client:
                response = client.post(base + "/api/chat", json=body)
            item["http_status"] = response.status_code
            if response.status_code == 200 and len(response.content) <= 131072:
                payload = response.json()
                item["done_reason"] = payload.get("done_reason")
                item["eval_count"] = payload.get("eval_count")
                content = payload.get("message", {}).get("content")
                if isinstance(content, str):
                    try:
                        parsed = json.loads(content)
                        item["json_object_parsed"] = isinstance(parsed, dict)
                        item["single_response_shape_valid"] = single_response_shape(parsed, question, "D1")
                    except json.JSONDecodeError:
                        item["error_kind"] = "model_json_invalid"
            else:
                item["error_kind"] = "http_status_or_size"
        except httpx.TimeoutException:
            item["error_kind"] = "read_timeout"
        except (httpx.HTTPError, ValueError, TypeError, AttributeError):
            item["error_kind"] = "transport_or_http_json_invalid"
        item["elapsed_ms"] = round((time.monotonic() - started) * 1000, 2)
        record["calls"].append(item)
        print(json.dumps({"question_index": index, "elapsed_ms": item["elapsed_ms"],
                          "done_reason": item["done_reason"],
                          "single_response_shape_valid": item["single_response_shape_valid"],
                          "error_kind": item["error_kind"]}), flush=True)
        if not item["single_response_shape_valid"]:
            break
    record["both_complete"] = len(record["calls"]) == 2 and all(
        item["single_response_shape_valid"] for item in record["calls"])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
