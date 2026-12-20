"""Validate the locked P5 synthetic holdout independently of retrieval ranks."""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import DatasetError, _lexical_similarity, load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402

P5 = ROOT / "fixtures" / "datasets_p5"
HISTORY = tuple(ROOT / "fixtures" / name for name in ("datasets", "datasets_q2", "datasets_p3"))
SEARCH = ROOT / "fixtures" / "datasets_p3_search" / "questions.jsonl"
VERSION = "dataset-p5-2026-12-20.1"
CATEGORIES = {"shipping", "refund", "exchange", "order_change", "product", "other"}
FIELDS = {
    "id", "template_id", "text", "split", "synthetic", "version", "author",
    "expected_category", "expected_questions", "question_count", "allowed_evidence",
    "expected_state", "expected_hold_reason_codes", "expect_ticket_action", "question_evidence",
}


def normalized(text: str) -> str:
    return " ".join(text.split()).casefold()


def validate_p5_dataset(p5: Path = P5) -> dict:
    info = validate_dataset(p5)
    if info["dataset_version"] != VERSION:
        raise DatasetError("P5 version mismatch")
    if (p5 / "dev.jsonl").read_bytes() != (HISTORY[0] / "dev.jsonl").read_bytes():
        raise DatasetError("P5 dev must copy original dev exactly")
    hold = load_split(p5, "holdout")
    states = Counter(row["expected_state"] for row in hold)
    if len(hold) != 20 or states != {"PROPOSED": 16, "HOLD": 4}:
        raise DatasetError("P5 holdout distribution mismatch")
    if sum(row["expect_ticket_action"] is True for row in hold) != 16:
        raise DatasetError("P5 ticket expectation mismatch")
    if {row["expected_category"] for row in hold} != CATEGORIES:
        raise DatasetError("P5 category coverage mismatch")
    previous = [row for directory in HISTORY for split in ("dev", "holdout") for row in load_split(directory, split)]
    search = [json.loads(line) for line in SEARCH.read_text(encoding="utf-8").splitlines() if line.strip()]
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    max_prior_similarity = 0.0
    max_internal_similarity = 0.0
    for index, row in enumerate(hold):
        label = row["id"]
        if set(row) != FIELDS or row["split"] != "holdout" or row["version"] != VERSION or row["synthetic"] is not True:
            raise DatasetError(f"{label}: incomplete P5 annotation")
        if row["question_count"] != len(row["expected_questions"]) or row["question_count"] != len(split_questions(row["text"])):
            raise DatasetError(f"{label}: question count mismatch")
        if [q.get("index") for q in row["expected_questions"]] != list(range(row["question_count"])):
            raise DatasetError(f"{label}: question index mismatch")
        gold = row["question_evidence"]
        if not isinstance(gold, list) or [q.get("index") for q in gold] != list(range(row["question_count"])):
            raise DatasetError(f"{label}: question evidence index mismatch")
        proposed = row["expected_state"] == "PROPOSED"
        if proposed and (row["expected_hold_reason_codes"] or row["expect_ticket_action"] is not True or any(q["status"] != "SUPPORTED" for q in row["expected_questions"])):
            raise DatasetError(f"{label}: inconsistent PROPOSED annotation")
        if not proposed and (not row["expected_hold_reason_codes"] or row["expect_ticket_action"] is not False):
            raise DatasetError(f"{label}: inconsistent HOLD annotation")
        for question, item in zip(row["expected_questions"], gold, strict=True):
            if set(item) != {"index", "refs"} or not isinstance(item["refs"], list):
                raise DatasetError(f"{label}: malformed question evidence")
            if question["status"] != "SUPPORTED" and item["refs"]:
                raise DatasetError(f"{label}: unsupported question has gold refs")
            if proposed and not item["refs"]:
                raise DatasetError(f"{label}: supported question lacks gold refs")
            for ref in item["refs"]:
                if ref not in row["allowed_evidence"]:
                    raise DatasetError(f"{label}: question ref outside allowed evidence")
        for ref in row["allowed_evidence"]:
            if set(ref) != {"doc_id", "section_id"}:
                raise DatasetError(f"{label}: malformed gold ref")
            section = corpus.get_section(ref["doc_id"], ref["section_id"])
            if section is None or not corpus.applicable(section, row["text"]):
                raise DatasetError(f"{label}: missing or inapplicable gold evidence {ref}")
        if proposed and not row["allowed_evidence"]:
            raise DatasetError(f"{label}: missing gold evidence")
        for old in previous:
            if label == old["id"] or row["template_id"] == old["template_id"] or normalized(row["text"]) == normalized(old["text"]):
                raise DatasetError(f"P5 leakage: {label} vs {old['id']}")
            similarity = _lexical_similarity(row["text"], old["text"])
            max_prior_similarity = max(max_prior_similarity, similarity)
            if similarity >= 0.5:
                raise DatasetError(f"P5 3-gram leakage: {label} vs {old['id']} similarity={similarity:.4f}")
        for old in search:
            if label == old["id"] or row["template_id"] == old.get("template_id") or normalized(row["text"]) == normalized(old["question"]):
                raise DatasetError(f"P5 search leakage: {label} vs {old['id']}")
            similarity = _lexical_similarity(row["text"], old["question"])
            max_prior_similarity = max(max_prior_similarity, similarity)
            if similarity >= 0.5:
                raise DatasetError(f"P5 search 3-gram leakage: {label} vs {old['id']} similarity={similarity:.4f}")
        for old in hold[:index]:
            similarity = _lexical_similarity(row["text"], old["text"])
            max_internal_similarity = max(max_internal_similarity, similarity)
            if normalized(row["text"]) == normalized(old["text"]) or similarity >= 0.5:
                raise DatasetError(f"P5 internal leakage: {label} vs {old['id']}")
    info.update({
        "expected_states": dict(states),
        "categories": dict(Counter(row["expected_category"] for row in hold)),
        "max_prior_similarity": round(max_prior_similarity, 4),
        "max_internal_similarity": round(max_internal_similarity, 4),
    })
    return info


if __name__ == "__main__":
    print(json.dumps(validate_p5_dataset(), ensure_ascii=False, indent=2, sort_keys=True))
