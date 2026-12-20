"""Dev-only, bounded Ollama streaming probe. Never persist prompt or model text."""

from __future__ import annotations

import argparse
import json
import multiprocessing as mp
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import DEFAULT_CORPUS_DIR, Settings  # noqa: E402
from app.corpus import load_corpus  # noqa: E402
from app.providers import build_messages  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.safe_http import validate_loopback_url  # noqa: E402
from app.text import split_questions  # noqa: E402

LIMIT_SECONDS = 25.0
STAT_KEYS = ("total_duration", "load_duration", "prompt_eval_count", "prompt_eval_duration", "eval_count", "eval_duration")


def dev_case(case_id: str) -> dict:
    """Only synthetic multi-question cases in the configured development split are eligible."""
    if not case_id.startswith("dev-"):
        raise ValueError("case ID must be an original dev case")
    path = Settings.from_env().dataset_dir / "dev.jsonl"
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row.get("id") == case_id:
            if row.get("synthetic") is not True or len(split_questions(row["text"])) < 2:
                raise ValueError("case must be synthetic and multi-question")
            return row
    raise ValueError("unknown dev case ID")


def _safe_stats(event: dict) -> dict[str, int]:
    return {key: event[key] for key in STAT_KEYS if type(event.get(key)) is int and event[key] >= 0}


def probe_stream(case_id: str) -> dict:
    """Runs in a disposable process; returns an allowlisted summary only."""
    started = time.monotonic()
    result: dict = {"case_id": case_id, "first_chunk_ms": None, "first_content_ms": None, "chunk_count": 0,
                    "character_count": 0, "done": False, "done_stats": {}, "elapsed_ms": 0, "error": None}
    try:
        row = dev_case(case_id)
        settings = Settings.from_env()
        base = validate_loopback_url(settings.ollama_url).normalized_base
        questions = split_questions(row["text"])
        corpus = load_corpus(DEFAULT_CORPUS_DIR)
        hits, _ = select_retrieval_hits(corpus, row["text"], questions, focused=False, top_k=3)
        body = {"model": settings.ollama_model,
                "messages": build_messages(inquiry_text=row["text"], questions=questions, hits=hits),
                "stream": True, "format": "json",
                "options": {"temperature": 0, "seed": settings.model_seed, "num_ctx": 4096}}
        with (
            httpx.Client(trust_env=False, follow_redirects=False, timeout=LIMIT_SECONDS) as client,
            client.stream("POST", base + "/api/chat", json=body) as response,
        ):
                if response.status_code != 200:
                    result["error"] = "HTTP_STATUS"
                else:
                    for line in response.iter_lines():
                        if not line:
                            continue
                        event = json.loads(line)
                        if not isinstance(event, dict):
                            raise ValueError("invalid stream event")
                        if result["first_chunk_ms"] is None:
                            result["first_chunk_ms"] = round((time.monotonic() - started) * 1000, 2)
                        result["chunk_count"] += 1
                        content = event.get("message", {}).get("content", "")
                        if isinstance(content, str):
                            if content and result["first_content_ms"] is None:
                                result["first_content_ms"] = round((time.monotonic() - started) * 1000, 2)
                            result["character_count"] += len(content)
                        if event.get("done") is True:
                            result["done"] = True
                            result["done_stats"] = _safe_stats(event)
                            break
    except httpx.TimeoutException:
        result["error"] = "HTTP_TIMEOUT"
    except httpx.HTTPError:
        result["error"] = "HTTP_ERROR"
    except Exception:
        result["error"] = "PROBE_ERROR"
    result["elapsed_ms"] = round((time.monotonic() - started) * 1000, 2)
    return result


def _worker(conn, case_id: str, probe) -> None:
    try:
        conn.send(probe(case_id))
    except BaseException:
        conn.send({"error": "WORKER_ERROR"})
    finally:
        conn.close()


def _sanitize(case_id: str, raw: dict, elapsed_ms: float) -> dict:
    """Do not trust child or HTTP data as an output schema."""
    def nonnegative_number(value):
        return round(float(value), 2) if type(value) in (int, float) and 0 <= value < 1e12 else None

    errors = {None, "HTTP_STATUS", "HTTP_TIMEOUT", "HTTP_ERROR", "PROBE_ERROR", "WORKER_ERROR", "PARENT_TIMEOUT"}
    return {"case_id": case_id,
            "first_chunk_ms": nonnegative_number(raw.get("first_chunk_ms")),
            "first_content_ms": nonnegative_number(raw.get("first_content_ms")),
            "chunk_count": raw.get("chunk_count") if type(raw.get("chunk_count")) is int and raw["chunk_count"] >= 0 else 0,
            "character_count": raw.get("character_count") if type(raw.get("character_count")) is int and raw["character_count"] >= 0 else 0,
            "done": raw.get("done") is True,
            "done_stats": _safe_stats(raw.get("done_stats") if isinstance(raw.get("done_stats"), dict) else {}),
            "elapsed_ms": nonnegative_number(elapsed_ms),
            "error": raw.get("error") if raw.get("error") in errors else "WORKER_ERROR"}


def run_bounded(case_id: str, probe=probe_stream, limit_seconds: float = LIMIT_SECONDS) -> dict:
    dev_case(case_id)
    started = time.monotonic()
    recv, send = mp.Pipe(duplex=False)
    child = mp.Process(target=_worker, args=(send, case_id, probe))
    child.start()
    send.close()
    try:
        child.join(limit_seconds)
        if child.is_alive():
            child.terminate()
            child.join(2)
            if child.is_alive():
                child.kill()
                child.join()
            raw = {"error": "PARENT_TIMEOUT"}
        elif recv.poll():
            raw = recv.recv()
        else:
            raw = {"error": "WORKER_ERROR"}
    finally:
        recv.close()
    return _sanitize(case_id, raw, round((time.monotonic() - started) * 1000, 2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run_bounded(args.case_id)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    mp.freeze_support()
    main()
