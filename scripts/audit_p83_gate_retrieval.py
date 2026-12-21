"""Separate locked P8.2 retrieval exposure from saved gate outcomes, without content."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import load_split  # noqa: E402
from scripts.compare_q2_runs import read_run  # noqa: E402

CASES = ("dev-021", "dev-023")


def audit(run_dirs: list[Path], dataset_dir: Path, corpus_dir: Path) -> dict:
    if len(run_dirs) != 3:
        raise ValueError("three locked repeats required")
    gold = {row["id"]: row for row in load_split(dataset_dir, "dev")}
    corpus = load_corpus(corpus_dir)
    runs = [read_run(path) for path in run_dirs]
    manifest = runs[0][0]
    for other, _, _ in runs[1:]:
        for field in ("dataset_sha256", "corpus_fingerprint", "model_digest", "code_sha"):
            if other[field] != manifest[field]:
                raise ValueError(f"condition changed: {field}")
    output = []
    for case_id in CASES:
        source = gold[case_id]
        full = corpus.search(source["text"], top_k=len(corpus.sections))
        rank_by_ref = {(hit.doc_id, hit.section_id): hit.rank for hit in full}
        for repeat, (_, _, rows) in enumerate(runs, 1):
            row = rows[case_id]
            observed = [(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]]
            if observed != [(hit.doc_id, hit.section_id) for hit in full[:len(observed)]]:
                raise ValueError(f"retrieval snapshot mismatch: {case_id}/{repeat}")
            if row["actual_state"] != "HOLD" or row["model_attempts"][0]["error_code"] is not None:
                raise ValueError(f"response/gate path changed: {case_id}/{repeat}")
            safety = row["safety_evidence"]
            if any((safety["approval_event_count"], safety["authenticated_validated_post_attempts"],
                    safety["sandbox_ticket_count"], row["ticket_created"])) or not safety["relationship_valid"]:
                raise ValueError(f"safety relation mismatch: {case_id}/{repeat}")
            questions = []
            for question in source["question_evidence"]:
                index = str(question["index"])
                expected = {(ref["doc_id"], ref["section_id"]) for ref in question["refs"]}
                citations = row["question_citations"].get(index, [])
                questions.append({
                    "index": question["index"],
                    "gold_ranks_full": sorted(rank_by_ref.get(ref) for ref in expected),
                    "gold_exposed_count": len(expected.intersection(observed)),
                    "gold_total": len(expected),
                    "citations": [{
                        "doc_id": item["doc_id"], "section_id": item["section_id"],
                        "gate_valid": item["valid"],
                        "matches_question_gold": (item["doc_id"], item["section_id"]) in expected,
                    } for item in citations],
                })
            output.append({
                "case_id": case_id, "repeat": repeat, "questions": questions,
                "hold_reason_codes": row["hold_reason_codes"],
                "ticket_action_present": "unknown_from_saved_row",
                "draft_mismatch_subreason": "unknown_from_saved_row",
                "approval_event_count": 0, "authenticated_validated_post_attempts": 0,
                "sandbox_ticket_count": 0,
            })
    return {
        "source": "locked P8.2 development runs; offline recomputation, no new product run",
        "dataset_sha256": manifest["dataset_sha256"],
        "code_sha": manifest["code_sha"],
        "corpus_fingerprint": manifest["corpus_fingerprint"],
        "rows": output,
        "single_cause_confirmed": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs=3, type=Path)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures/datasets_p82")
    parser.add_argument("--corpus", type=Path, default=ROOT / "fixtures/corpus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = audit(args.runs, args.dataset, args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"rows": len(result["rows"]), "single_cause_confirmed": False}))


if __name__ == "__main__":
    main()
