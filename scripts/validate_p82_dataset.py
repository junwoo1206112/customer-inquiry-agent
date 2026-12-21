"""Validate P8.2 development lock, question evidence, and prior holdout overlap risk."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import _lexical_similarity, load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402


def validate(dataset_dir: Path) -> dict:
    checked = validate_dataset(dataset_dir)
    rows = load_split(dataset_dir, "dev")
    if ([row["id"] for row in rows] != ["dev-017", "dev-021", "dev-022", "dev-023", "dev-024"]
            or checked["holdout_count"] != 0 or checked["manifest"].get("human_gold_review") is not False):
        raise ValueError("P8.2 development lock differs from preregistration")
    source = {row["id"]: row for row in load_split(ROOT / "fixtures/datasets_p8", "dev")}
    corpus = load_corpus(ROOT / "fixtures/corpus")
    for row in rows:
        if row["id"] in source:
            expected = {key: value for key, value in source[row["id"]].items() if key != "version"}
            actual = {key: value for key, value in row.items() if key != "version"}
            if actual != expected:
                raise ValueError(f"previous P8 gold changed: {row['id']}")
        count = len(split_questions(row["text"]))
        if row["question_count"] != count or len(row["question_evidence"]) != count:
            raise ValueError(f"question evidence count mismatch: {row['id']}")
        allowed = {(ref["doc_id"], ref["section_id"]) for ref in row["allowed_evidence"]}
        cited = set()
        for index, question in enumerate(row["question_evidence"]):
            if question["index"] != index:
                raise ValueError(f"question index mismatch: {row['id']}")
            for ref in question["refs"]:
                key = (ref["doc_id"], ref["section_id"])
                if key not in corpus.sections:
                    raise ValueError(f"unknown corpus reference: {row['id']}/{index}")
                cited.add(key)
        if allowed != cited:
            raise ValueError(f"allowed evidence mismatch: {row['id']}")
    previous = load_split(ROOT / "fixtures/datasets_p7", "holdout")
    overlap = []
    for row in rows:
        best = max(((_lexical_similarity(row["text"], old["text"]), old["id"]) for old in previous),
                   default=(0.0, None))
        overlap.append({"case_id": row["id"], "nearest_p7_holdout_id": best[1],
                        "lexical_similarity": round(best[0], 4)})
    return {"dataset_version": checked["dataset_version"],
            "dev_sha256": checked["manifest"]["splits"]["dev"]["sha256"],
            "dev_count": 5, "holdout_count": 0, "human_gold_review": False,
            "question_refs_verified": True, "previous_p8_gold_unchanged": True,
            "prior_public_holdout_overlap_risk": overlap}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures/datasets_p82")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = validate(args.dataset)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
