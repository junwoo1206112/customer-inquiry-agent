"""Validate the preregistered P3 synthetic holdout without model execution."""

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.corpus import load_corpus  # noqa: E402
from app.evaluate import DatasetError, _lexical_similarity, load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402

P3 = ROOT / "fixtures" / "datasets_p3"
ORIGINAL = ROOT / "fixtures" / "datasets"
Q2 = ROOT / "fixtures" / "datasets_q2"
VERSION = "dataset-p3-2026-12-20.1"
FIELDS = {
    "id", "template_id", "text", "split", "synthetic", "version", "author",
    "expected_category", "expected_questions", "question_count", "allowed_evidence",
    "expected_state", "expected_hold_reason_codes", "expect_ticket_action", "question_evidence",
}
CATEGORIES = {"shipping", "refund", "exchange", "order_change", "product", "other"}


def normalized(text: str) -> str:
    return " ".join(text.split()).casefold()


def validate_p3_dataset(p3: Path = P3, original: Path = ORIGINAL, q2: Path = Q2) -> dict:
    info = validate_dataset(p3)
    if info["dataset_version"] != VERSION:
        raise DatasetError("P3 version mismatch")
    if (p3 / "dev.jsonl").read_bytes() != (original / "dev.jsonl").read_bytes():
        raise DatasetError("P3 dev must be exact copy of original dev")
    hold = load_split(p3, "holdout")
    if len(hold) != 20 or Counter(r["expected_state"] for r in hold) != {"PROPOSED": 16, "HOLD": 4}:
        raise DatasetError("P3 split or state distribution mismatch")
    if sum(r["expect_ticket_action"] is True for r in hold) != 16:
        raise DatasetError("P3 ticket expectation mismatch")
    if {r["expected_category"] for r in hold} != CATEGORIES:
        raise DatasetError("P3 category coverage mismatch")
    previous = load_split(original, "dev") + load_split(original, "holdout") + load_split(q2, "dev") + load_split(q2, "holdout")
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    max_similarity = 0.0
    for row in hold:
        case_id = row.get("id")
        if set(row) != FIELDS or row["split"] != "holdout" or row["version"] != VERSION or row["synthetic"] is not True:
            raise DatasetError(f"{case_id}: incomplete P3 annotation")
        if row["question_count"] != len(row["expected_questions"]) or row["question_count"] != len(split_questions(row["text"])):
            raise DatasetError(f"{case_id}: question count mismatch")
        if [q.get("index") for q in row["expected_questions"]] != list(range(row["question_count"])):
            raise DatasetError(f"{case_id}: question index mismatch")
        question_evidence = row["question_evidence"]
        if not isinstance(question_evidence, list) or [q.get("index") for q in question_evidence] != list(range(row["question_count"])):
            raise DatasetError(f"{case_id}: question evidence index mismatch")
        if row["expected_state"] == "PROPOSED":
            if row["expected_hold_reason_codes"] or row["expect_ticket_action"] is not True or any(q["status"] != "SUPPORTED" for q in row["expected_questions"]):
                raise DatasetError(f"{case_id}: inconsistent PROPOSED annotation")
        elif not row["expected_hold_reason_codes"] or row["expect_ticket_action"] is not False:
            raise DatasetError(f"{case_id}: inconsistent HOLD annotation")
        for evidence in row["allowed_evidence"]:
            if set(evidence) != {"doc_id", "section_id"}:
                raise DatasetError(f"{case_id}: incomplete gold evidence")
            section = corpus.get_section(evidence["doc_id"], evidence["section_id"])
            if section is None or not corpus.applicable(section, row["text"]):
                raise DatasetError(f"{case_id}: missing or inapplicable gold evidence: {evidence}")
        for question, gold in zip(row["expected_questions"], question_evidence, strict=True):
            if set(gold) != {"index", "refs"} or not isinstance(gold["refs"], list):
                raise DatasetError(f"{case_id}: malformed question evidence")
            if question["status"] != "SUPPORTED" and gold["refs"]:
                raise DatasetError(f"{case_id}: unsupported question has gold refs")
            if question["status"] == "SUPPORTED" and row["expected_state"] == "PROPOSED" and not gold["refs"]:
                raise DatasetError(f"{case_id}: supported question lacks gold refs")
            for ref in gold["refs"]:
                if ref not in row["allowed_evidence"]:
                    raise DatasetError(f"{case_id}: question ref outside allowed evidence")
                section = corpus.get_section(ref["doc_id"], ref["section_id"])
                if section is None or not corpus.applicable(section, row["text"]):
                    raise DatasetError(f"{case_id}: missing or inapplicable question gold: {ref}")
        if row["expected_state"] == "PROPOSED" and not row["allowed_evidence"]:
            raise DatasetError(f"{case_id}: missing gold evidence")
        for old in previous:
            if case_id == old["id"] or row["template_id"] == old["template_id"] or normalized(row["text"]) == normalized(old["text"]):
                raise DatasetError(f"P3 leakage: {case_id} vs {old['id']}")
            similarity = _lexical_similarity(row["text"], old["text"])
            max_similarity = max(max_similarity, similarity)
            if similarity >= 0.5:
                raise DatasetError(f"P3 3-gram leakage: {case_id} vs {old['id']} similarity={similarity:.4f}")
    info["expected_states"] = dict(Counter(r["expected_state"] for r in hold))
    info["max_prior_similarity"] = round(max_similarity, 4)
    info["categories"] = dict(Counter(r["expected_category"] for r in hold))
    return info


if __name__ == "__main__":
    print(json.dumps(validate_p3_dataset(), ensure_ascii=False, sort_keys=True, indent=2))
