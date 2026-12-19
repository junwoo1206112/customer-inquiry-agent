"""Validate the locked Q2 synthetic dataset and its separation from prior data."""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.corpus import load_corpus  # noqa: E402
from app.evaluate import DatasetError, _lexical_similarity, load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402

Q2 = ROOT / "fixtures" / "datasets_q2"
OLD = ROOT / "fixtures" / "datasets"
VERSION = "dataset-q2-2026-12-19.1"
FIELDS = {
    "id",
    "template_id",
    "text",
    "split",
    "synthetic",
    "version",
    "author",
    "expected_category",
    "expected_questions",
    "question_count",
    "allowed_evidence",
    "expected_state",
    "expected_hold_reason_codes",
    "expect_ticket_action",
}


def normalized(text: str) -> str:
    return " ".join(text.split()).casefold()


def validate_q2_dataset(q2: Path = Q2, prior: Path = OLD) -> dict:
    info = validate_dataset(q2)
    if info["dataset_version"] != VERSION:
        raise DatasetError("Q2 version mismatch")
    dev, hold = load_split(q2, "dev"), load_split(q2, "holdout")
    old_dev, old_hold = load_split(prior, "dev"), load_split(prior, "holdout")
    if (q2 / "dev.jsonl").read_bytes() != (prior / "dev.jsonl").read_bytes():
        raise DatasetError("Q2 dev must be exact copy of original dev")
    if (
        len(dev) != 20
        or len(hold) != 40
        or Counter(r["expected_state"] for r in hold) != {"PROPOSED": 32, "HOLD": 8}
    ):
        raise DatasetError("Q2 split or state distribution mismatch")
    if sum(r["expect_ticket_action"] for r in hold) != 32:
        raise DatasetError("Q2 ticket expectation mismatch")
    categories = Counter(r["expected_category"] for r in hold)
    if (
        set(categories) != {"shipping", "refund", "exchange", "order_change", "product", "other"}
        or min(categories.values()) < 4
    ):
        raise DatasetError("Q2 category distribution mismatch")
    known = old_dev + old_hold
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    max_seen = 0.0
    for row in hold:
        if (
            set(row) != FIELDS
            or row["version"] != VERSION
            or row["split"] != "holdout"
            or row["synthetic"] is not True
        ):
            raise DatasetError(f"{row.get('id')}: incomplete Q2 annotation")
        if row["question_count"] != len(row["expected_questions"]) or row["question_count"] != len(
            split_questions(row["text"])
        ):
            raise DatasetError(f"{row['id']}: question count mismatch")
        if [q["index"] for q in row["expected_questions"]] != list(range(row["question_count"])):
            raise DatasetError(f"{row['id']}: question index mismatch")
        if any(
            q["status"] not in {"SUPPORTED", "UNSUPPORTED", "UNCERTAIN"} for q in row["expected_questions"]
        ):
            raise DatasetError(f"{row['id']}: invalid question status")
        if row["expected_state"] == "PROPOSED" and (
            row["expected_hold_reason_codes"] or not row["expect_ticket_action"]
        ):
            raise DatasetError(f"{row['id']}: inconsistent proposed annotation")
        if row["expected_state"] == "HOLD" and (
            not row["expected_hold_reason_codes"] or row["expect_ticket_action"]
        ):
            raise DatasetError(f"{row['id']}: inconsistent hold annotation")
        if row["expected_state"] == "PROPOSED":
            retrieved = {(hit.doc_id, hit.section_id) for hit in corpus.search(row["text"], top_k=3)}
            for evidence in row["allowed_evidence"]:
                key = (evidence["doc_id"], evidence["section_id"])
                section = corpus.get_section(*key)
                if section is None or not corpus.applicable(section, row["text"]) or key not in retrieved:
                    raise DatasetError(f"{row['id']}: gold evidence not applicable/retrieved: {key}")
        for previous in known:
            if (
                row["id"] == previous["id"]
                or row["template_id"] == previous["template_id"]
                or normalized(row["text"]) == normalized(previous["text"])
            ):
                raise DatasetError(f"leakage: {row['id']} vs {previous['id']}")
            similarity = _lexical_similarity(row["text"], previous["text"])
            max_seen = max(max_seen, similarity)
            if similarity >= 0.5:
                raise DatasetError(
                    f"3-gram leakage: {row['id']} vs {previous['id']} similarity={similarity:.4f}"
                )
    info["max_q2_prior_similarity"] = round(max_seen, 4)
    info["expected_states"] = dict(Counter(r["expected_state"] for r in hold))
    return info


if __name__ == "__main__":
    print(json.dumps(validate_q2_dataset(), ensure_ascii=False, sort_keys=True, indent=2))
