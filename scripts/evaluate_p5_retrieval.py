"""Audit baseline and focused search exposure on the locked P5 holdout."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import load_split, validate_dataset  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402


def evaluate_retrieval(
    dataset_dir: Path = ROOT / "fixtures" / "datasets_p5",
    corpus_dir: Path = ROOT / "fixtures" / "corpus",
) -> dict:
    validation = validate_dataset(dataset_dir)
    rows = load_split(dataset_dir, "holdout")
    corpus = load_corpus(corpus_dir)
    cases = []
    totals = {
        "baseline_exposed": 0, "candidate_exposed": 0,
        "supported_questions": 0,
        "baseline_appropriate_candidates": 0, "baseline_candidates": 0,
        "candidate_appropriate_candidates": 0, "candidate_candidates": 0,
    }
    for row in rows:
        questions = split_questions(row["text"])
        if len(questions) != len(row["expected_questions"]):
            raise ValueError(f"{row['id']}: server question count differs from gold")
        by_index = {item["index"]: item for item in row["question_evidence"]}
        baseline, baseline_strategy = select_retrieval_hits(
            corpus, row["text"], questions, focused=False, top_k=3
        )
        candidate, candidate_strategy = select_retrieval_hits(
            corpus, row["text"], questions, focused=True, top_k=3
        )
        case = {
            "case_id": row["id"],
            "expected_state": row["expected_state"],
            "baseline_strategy": baseline_strategy,
            "candidate_strategy": candidate_strategy,
            "baseline_hits": [(hit.doc_id, hit.section_id) for hit in baseline],
            "candidate_hits": [(hit.doc_id, hit.section_id) for hit in candidate],
            "questions": [],
        }
        all_gold: set[tuple[str, str]] = set()
        for question in row["expected_questions"]:
            index = question["index"]
            if question["status"] != "SUPPORTED":
                continue
            refs = {
                (ref["doc_id"], ref["section_id"])
                for ref in by_index[index]["refs"]
            }
            all_gold.update(refs)
            baseline_exposed = any((hit.doc_id, hit.section_id) in refs for hit in baseline)
            candidate_exposed = any((hit.doc_id, hit.section_id) in refs for hit in candidate)
            case["questions"].append({
                "index": index,
                "baseline_exposed": baseline_exposed,
                "candidate_exposed": candidate_exposed,
            })
            totals["supported_questions"] += 1
            totals["baseline_exposed"] += baseline_exposed
            totals["candidate_exposed"] += candidate_exposed
        for name, hits in (("baseline", baseline), ("candidate", candidate)):
            totals[f"{name}_candidates"] += len(hits)
            totals[f"{name}_appropriate_candidates"] += sum(
                (hit.doc_id, hit.section_id) in all_gold for hit in hits
            )
        cases.append(case)
    return {
        "dataset_version": validation["dataset_version"],
        "dataset_sha256": hashlib.sha256((dataset_dir / "holdout.jsonl").read_bytes()).hexdigest(),
        "corpus_fingerprint": corpus.fingerprint,
        "case_count": len(cases),
        "metrics": totals,
        "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset-dir", type=Path, default=ROOT / "fixtures" / "datasets_p5")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate_retrieval(args.dataset_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("dataset_sha256", "case_count", "metrics")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
