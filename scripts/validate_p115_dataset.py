"""Validate locked P11.5 gold, full top-one answer, and historical overlap."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import _lexical_similarity, validate_dataset  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402

DATA = ROOT / "fixtures" / "datasets_p115"


def _text(row: dict) -> str:
    return str(row.get("text") or row.get("question") or "")


def validate() -> dict:
    lock = validate_dataset(DATA)
    if (lock["dev_count"], lock["holdout_count"]) != (6, 0):
        raise ValueError("P11.5 requires exactly six development rows and no holdout")
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    rows = [json.loads(line) for line in (DATA / "dev.jsonl").read_text(encoding="utf-8").splitlines()]
    if [row["id"] for row in rows] != [f"p115-dev-{i:03d}" for i in range(1, 7)]:
        raise ValueError("P11.5 case IDs changed")
    if [row["diagnostic_group"] for row in rows] != [
            "action-shipping-target", "action-account-target", "supported-payment-control",
            "supported-order-control", "unsupported-payment-control", "unsupported-order-control"]:
        raise ValueError("P11.5 target/control groups changed")
    if sum(row["expected_state"] == "PROPOSED" for row in rows) != 4:
        raise ValueError("P11.5 supported/HOLD balance changed")
    supported_top1 = 0
    relations = {}
    for row in rows:
        questions = split_questions(row["text"])
        if len(questions) != 2 or row["question_count"] != 2:
            raise ValueError(f"{row['id']}: segmentation changed")
        top1 = [corpus.search(question, top_k=1)[0] for question in questions]
        snapshot, strategy = select_retrieval_hits(corpus, row["text"], questions, focused=True, top_k=3)
        if strategy != "question-top1-v1" or len(snapshot) != 2:
            raise ValueError(f"{row['id']}: search hit collision")
        if (top1[0].doc_id, top1[0].section_id) == (top1[1].doc_id, top1[1].section_id):
            raise ValueError(f"{row['id']}: top-one sections must be distinct")
        for i, (gold, hit) in enumerate(zip(row["question_evidence"], top1, strict=True)):
            status = row["expected_questions"][i]["status"]
            if gold["index"] != i or row["expected_questions"][i]["index"] != i:
                raise ValueError(f"{row['id']}: gold index changed")
            if status == "SUPPORTED":
                if gold["refs"] != [{"doc_id": hit.doc_id, "section_id": hit.section_id}]:
                    raise ValueError(f"{row['id']}: supported top1 not gold")
                section = corpus.get_section(hit.doc_id, hit.section_id)
                if hit.quote != section.text:
                    raise ValueError(f"{row['id']}: top-one quote is not full gold section")
                supported_top1 += 1
            elif status != "UNSUPPORTED" or gold["refs"]:
                raise ValueError(f"{row['id']}: unsupported gold invalid")
        category0 = corpus.get_section(top1[0].doc_id, top1[0].section_id).document_category
        category1 = corpus.get_section(top1[1].doc_id, top1[1].section_id).document_category
        relations[row["id"]] = "same" if category0 == category1 else "different"
    if supported_top1 != 10:
        raise ValueError("P11.5 supported gold count changed")
    if [relations[f"p115-dev-{i:03d}"] for i in range(1, 7)] != [
            "same", "same", "same", "same", "same", "different"]:
        raise ValueError("P11.5 category topology changed")
    history = [(path, json.loads(line)) for path in (ROOT / "fixtures").glob("datasets*/**/*.jsonl")
               if "datasets_p115" not in str(path)
               for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for field in ("id", "template_id"):
        if {row[field] for row in rows} & {item.get(field) for _, item in history}:
            raise ValueError(f"P11.5 historical {field} overlap")
    def normalized(value: dict) -> str:
        return " ".join(_text(value).split())
    if {normalized(row) for row in rows} & {normalized(item) for _, item in history}:
        raise ValueError("P11.5 historical text overlap")
    best = max((_lexical_similarity(row["text"], _text(item)), row["id"], item.get("id"),
                str(path.relative_to(ROOT))) for row in rows for path, item in history)
    within = max((_lexical_similarity(left["text"], right["text"]), left["id"], right["id"])
                 for i, left in enumerate(rows) for right in rows[i + 1:])
    new_questions = [(row["id"], question) for row in rows for question in split_questions(row["text"])]
    old_questions = [(path, item.get("id"), question) for path, item in history
                     for question in split_questions(_text(item))]
    if {question for _, question in new_questions} & {question for _, _, question in old_questions}:
        raise ValueError("P11.5 historical exact question overlap")
    question_best = max((_lexical_similarity(question, old), cid, old_id,
                         str(path.relative_to(ROOT)))
                        for cid, question in new_questions for path, old_id, old in old_questions)
    return {"dataset_sha256": lock["manifest"]["splits"]["dev"]["sha256"],
            "historical_rows": len(history), "supported_top1": supported_top1,
            "category_relations": relations, "max_historical_similarity": best,
            "max_internal_similarity": within, "max_historical_question_similarity": question_best,
            "corpus_fingerprint": corpus.fingerprint,
            "semantic_gold_note": "AI-reviewed full top-one sentences directly answer supported questions; unsupported answers absent from whole corpus; no human review"}


if __name__ == "__main__":
    print(json.dumps(validate(), ensure_ascii=False, indent=2))
