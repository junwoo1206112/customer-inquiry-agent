"""Validate P11.1 locked controls and their retrieval/category topology."""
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

DATA = ROOT / "fixtures" / "datasets_p111"
CORPUS = ROOT / "fixtures" / "corpus"
EXPECTED_RELATIONS = {"p111-dev-005": "same", "p111-dev-006": "same",
                      "p111-dev-007": "same", "p111-dev-008": "different"}


def historical_text(row: dict) -> str:
    """Older search-question fixtures use `question` instead of `text`."""
    return str(row.get("text") or row.get("question") or "")


def validate() -> dict:
    lock = validate_dataset(DATA)
    if (lock["dev_count"], lock["holdout_count"]) != (8, 0):
        raise ValueError("P11.1 needs exactly eight development rows and no holdout")
    corpus = load_corpus(CORPUS)
    rows = [json.loads(line) for line in (DATA / "dev.jsonl").read_text(encoding="utf-8").splitlines()]
    if [row["id"] for row in rows] != [f"p111-dev-{i:03d}" for i in range(1, 9)]:
        raise ValueError("P11.1 case IDs changed")
    if sum(row["expected_state"] == "PROPOSED" for row in rows) != 4:
        raise ValueError("P11.1 supported/HOLD balance changed")
    supported_top1 = 0
    for row in rows:
        questions = split_questions(row["text"])
        if len(questions) != 2 or row["question_count"] != 2:
            raise ValueError(f"{row['id']}: question segmentation changed")
        first = [corpus.search(question, top_k=1)[0] for question in questions]
        snapshot, strategy = select_retrieval_hits(corpus, row["text"], questions, focused=True, top_k=3)
        if strategy != "question-top1-v1" or len(snapshot) != 2:
            raise ValueError(f"{row['id']}: not two distinct focused retrieval hits")
        for index, (gold, hit) in enumerate(zip(row["question_evidence"], first, strict=True)):
            if gold["index"] != index or row["expected_questions"][index]["index"] != index:
                raise ValueError(f"{row['id']}: gold index mismatch")
            if row["expected_questions"][index]["status"] == "SUPPORTED":
                if gold["refs"] != [{"doc_id": hit.doc_id, "section_id": hit.section_id}]:
                    raise ValueError(f"{row['id']}: supported top1 not gold")
                supported_top1 += 1
            elif gold["refs"]:
                raise ValueError(f"{row['id']}: unsupported question has gold citation")
        if row["id"] in EXPECTED_RELATIONS:
            section0 = corpus.get_section(first[0].doc_id, first[0].section_id)
            section1 = corpus.get_section(first[1].doc_id, first[1].section_id)
            relation = "same" if section0.document_category == section1.document_category else "different"
            if relation != EXPECTED_RELATIONS[row["id"]]:
                raise ValueError(f"{row['id']}: unsupported top1 category relation changed")
    if supported_top1 != 12:
        raise ValueError("P11.1 supported question count changed")
    history = [(path, json.loads(line)) for path in (ROOT / "fixtures").glob("datasets*/**/*.jsonl")
               if not any(f"datasets_{phase}" in str(path) for phase in ("p111", "p112", "p113", "p114", "p115"))
               for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for field in ("id", "template_id"):
        if {row[field] for row in rows} & {item.get(field) for _, item in history}:
            raise ValueError(f"P11.1 historical {field} overlap")
    if {" ".join(row["text"].split()) for row in rows} & {
            " ".join(historical_text(item).split()) for _, item in history}:
        raise ValueError("P11.1 historical text overlap")
    best = max((_lexical_similarity(row["text"], historical_text(item)),
                row["id"], item.get("id"), str(path.relative_to(ROOT)))
               for row in rows for path, item in history)
    within = max((_lexical_similarity(left["text"], right["text"]), left["id"], right["id"])
                 for i, left in enumerate(rows) for right in rows[i + 1:])
    return {"dataset_sha256": lock["manifest"]["splits"]["dev"]["sha256"],
            "historical_rows": len(history), "supported_top1": supported_top1,
            "max_historical_similarity": best, "max_internal_similarity": within,
            "corpus_fingerprint": corpus.fingerprint}


if __name__ == "__main__":
    print(json.dumps(validate(), ensure_ascii=False, indent=2))
