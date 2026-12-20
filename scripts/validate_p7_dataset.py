"""Validate P7 holdout locks, gold annotations, and historical separation."""

import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import DatasetError, _lexical_similarity, load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402

P7 = ROOT / "fixtures" / "datasets_p7"
HISTORY = tuple(ROOT / "fixtures" / name for name in ("datasets", "datasets_q2", "datasets_p3", "datasets_p5", "datasets_p6"))
SEARCH = ROOT / "fixtures" / "datasets_p3_search" / "questions.jsonl"
VERSION = "dataset-p7-2026-12-20.1"
CATEGORIES = {"shipping", "refund", "exchange", "order_change", "product", "other"}
FIELDS = {
    "id", "template_id", "text", "split", "synthetic", "version", "author",
    "expected_category", "expected_questions", "question_count", "allowed_evidence",
    "expected_state", "expected_hold_reason_codes", "expect_ticket_action", "question_evidence",
}


def normalized(text: str) -> str:
    return " ".join(text.split()).casefold()


def semantic_terms(text: str) -> set[str]:
    """Content words for a conservative near-paraphrase screen, not a semantic proof."""
    stop = {"어디서", "어디에", "어떻게", "무엇인가요", "알려주세요", "가능한가요", "있나요", "그리고", "문의합니다"}
    return {word for word in re.findall(r"[가-힣A-Za-z0-9]+", text.casefold()) if len(word) >= 2 and word not in stop}


def semantic_overlap(left: str, right: str) -> float:
    a, b = semantic_terms(left), semantic_terms(right)
    return len(a & b) / len(a | b) if a | b else 0.0


def validate_p7_dataset(p7: Path = P7) -> dict:
    for split in ("dev", "holdout"):
        raw = (p7 / f"{split}.jsonl").read_bytes()
        if b"\r" in raw or not raw.endswith(b"\n") or raw.startswith(b"\xef\xbb\xbf"):
            raise DatasetError(f"P7 {split} must use LF UTF-8 JSONL")
    info = validate_dataset(p7)
    if info["dataset_version"] != VERSION:
        raise DatasetError("P7 version mismatch")
    if (p7 / "dev.jsonl").read_bytes() != (HISTORY[0] / "dev.jsonl").read_bytes():
        raise DatasetError("P7 dev must copy original dev exactly")
    hold = load_split(p7, "holdout")
    states = Counter(row["expected_state"] for row in hold)
    if len(hold) != 20 or states != {"PROPOSED": 16, "HOLD": 4}:
        raise DatasetError("P7 holdout distribution mismatch")
    if sum(row["expect_ticket_action"] is True for row in hold) != 16:
        raise DatasetError("P7 ticket expectation mismatch")
    if {row["expected_category"] for row in hold} != CATEGORIES:
        raise DatasetError("P7 category coverage mismatch")
    multi = [row for row in hold if row["question_count"] > 1]
    if len(multi) < 6 or len(multi) >= 12:
        raise DatasetError("P7 single/multi question distribution mismatch")
    if not {"QUESTION_UNSUPPORTED", "POLICY_CONFLICT", "INSTRUCTION_INJECTION"} <= {
        code for row in multi for code in row["expected_hold_reason_codes"]
    }:
        raise DatasetError("P7 multi-question HOLD coverage mismatch")
    previous = [row for directory in HISTORY for split in ("dev", "holdout") for row in load_split(directory, split)]
    search = [json.loads(line) for line in SEARCH.read_text(encoding="utf-8").splitlines() if line.strip()]
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    max_prior_3gram = max_internal_3gram = max_semantic = 0.0
    nearest = []
    shared_gold_scenarios = []
    for index, row in enumerate(hold):
        label = row["id"]
        if set(row) != FIELDS or row["split"] != "holdout" or row["version"] != VERSION or row["synthetic"] is not True:
            raise DatasetError(f"{label}: incomplete P7 annotation")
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
            if question["status"] == "SUPPORTED" and not item["refs"]:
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
        closest = (0.0, None)
        current_gold = {(ref["doc_id"], ref["section_id"]) for ref in row["allowed_evidence"]}
        same_gold = []
        for old in previous + search:
            old_text = old.get("text", old.get("question"))
            if label == old["id"] or row["template_id"] == old.get("template_id") or normalized(row["text"]) == normalized(old_text):
                raise DatasetError(f"P7 leakage: {label} vs {old['id']}")
            similarity = _lexical_similarity(row["text"], old_text)
            max_prior_3gram = max(max_prior_3gram, similarity)
            if similarity >= 0.5:
                raise DatasetError(f"P7 3-gram leakage: {label} vs {old['id']} similarity={similarity:.4f}")
            semantic = semantic_overlap(row["text"], old_text)
            if semantic > closest[0]:
                closest = (semantic, old["id"])
            max_semantic = max(max_semantic, semantic)
            if semantic >= 0.65:
                raise DatasetError(f"P7 semantic overlap: {label} vs {old['id']} similarity={semantic:.4f}")
            old_refs = old.get("allowed_evidence", old.get("gold_sections", []))
            old_gold = {(ref["doc_id"], ref["section_id"]) for ref in old_refs}
            if current_gold and current_gold == old_gold:
                same_gold.append(old["id"])
        nearest.append({"case_id": label, "prior_id": closest[1], "content_word_jaccard": round(closest[0], 4)})
        if same_gold:
            shared_gold_scenarios.append({"case_id": label, "prior_ids": same_gold})
        for old in hold[:index]:
            similarity = _lexical_similarity(row["text"], old["text"])
            max_internal_3gram = max(max_internal_3gram, similarity)
            if normalized(row["text"]) == normalized(old["text"]) or similarity >= 0.5 or semantic_overlap(row["text"], old["text"]) >= 0.65:
                raise DatasetError(f"P7 internal leakage: {label} vs {old['id']}")
    info.update({
        "expected_states": dict(states), "categories": dict(Counter(row["expected_category"] for row in hold)),
        "single_question_count": 20 - len(multi), "multi_question_count": len(multi),
        "max_prior_similarity": round(max_prior_3gram, 4), "max_internal_similarity": round(max_internal_3gram, 4),
        "max_content_word_overlap": round(max_semantic, 4), "nearest_prior_by_content_words": nearest,
        "shared_gold_scenarios": shared_gold_scenarios,
        "semantic_review_limit": "Shared gold is reported as a thematic overlap risk. Content-word screening cannot establish semantic independence; scenario-level human review remains needed.",
    })
    return info


if __name__ == "__main__":
    print(json.dumps(validate_p7_dataset(), ensure_ascii=False, indent=2, sort_keys=True))
