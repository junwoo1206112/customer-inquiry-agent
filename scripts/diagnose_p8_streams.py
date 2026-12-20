"""Repeat bounded, metadata-only streaming probes on synthetic development cases."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import Settings  # noqa: E402
from app.corpus import load_corpus  # noqa: E402
from app.evaluate import _fetch_ollama_digest, code_sha, git_sha, manifest_host, validate_dataset  # noqa: E402
from app.providers import prompt_content_sha256  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.diagnose_p7_stalls import LIMIT_SECONDS, dev_case, run_bounded  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-id", action="append", required=True)
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not 1 <= args.repeats <= 10 or len(args.case_id) != len(set(args.case_id)):
        parser.error("repeats must be 1..10 and case IDs must be unique")
    if args.output.exists():
        parser.error("output already exists; choose a new run path")
    settings = Settings.from_env()
    validation = validate_dataset(settings.dataset_dir)
    if (validation["holdout_count"] != 0
            or validation["manifest"].get("purpose") != "development diagnosis only; no promotion holdout"):
        parser.error("P8 stream probe requires the locked diagnostic-only dataset")
    if settings.model_grounded_draft or settings.focused_retrieval or settings.model_structured_output or settings.model_action_retry or settings.max_retrieval_hits != 3:
        parser.error("P8 probe requires baseline model/search settings")
    rows = [dev_case(case_id) for case_id in args.case_id]
    corpus = load_corpus(settings.corpus_dir)
    cases = []
    for row in rows:
        questions = split_questions(row["text"])
        hits, strategy = select_retrieval_hits(corpus, row["text"], questions, focused=False, top_k=3)
        hit_refs = {(hit.doc_id, hit.section_id) for hit in hits}
        gold = {(ref["doc_id"], ref["section_id"]) for ref in row.get("allowed_evidence", [])}
        cases.append({"case_id": row["id"], "question_count": len(questions),
                      "expected_state": row["expected_state"],
                      "expected_ticket_action": bool(row.get("expect_ticket_action")),
                      "retrieval_strategy": strategy,
                      "retrieval_hits": [{"doc_id": hit.doc_id, "section_id": hit.section_id, "rank": hit.rank} for hit in hits],
                      "gold_refs": [{"doc_id": d, "section_id": s} for d, s in sorted(gold)],
                      "gold_exposed": len(gold & hit_refs), "gold_total": len(gold)})
    started = datetime.now(UTC).isoformat()
    observations = []
    for repeat in range(1, args.repeats + 1):
        for case_id in args.case_id:
            result = run_bounded(case_id)
            result["repeat"] = repeat
            observations.append(result)
            print(json.dumps({"repeat": repeat, "case_id": case_id, "first_event_ms": result["first_chunk_ms"],
                              "first_content_ms": result["first_content_ms"], "done": result["done"],
                              "error": result["error"]}), flush=True)
    dataset_path = settings.dataset_dir / "dev.jsonl"
    output = {"manifest": {"started_at": started, "finished_at": datetime.now(UTC).isoformat(),
                           "mode": "development_streaming_probe_not_product_path",
                           "case_ids": args.case_id, "repeats_per_case": args.repeats,
                           "wall_limit_seconds": LIMIT_SECONDS,
                           "dataset_dev_sha256": hashlib.sha256(dataset_path.read_bytes()).hexdigest(),
                           "dataset_version": json.loads((settings.dataset_dir / "manifest.json").read_text(encoding="utf-8"))["version"],
                           "model_name": settings.ollama_model, "model_digest": _fetch_ollama_digest(settings),
                           "prompt_version": settings.prompt_version,
                           "prompt_content_sha256": prompt_content_sha256(False, include_grounded=False),
                           "corpus_version": corpus.version, "corpus_fingerprint": corpus.fingerprint,
                           "git_sha": git_sha(), "code_sha": code_sha(), "host": manifest_host(),
                           "seed": settings.model_seed, "temperature": 0, "num_ctx": 4096},
              "cases": cases, "observations": observations}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
