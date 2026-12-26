"""Validate locked P11.2/P11.3 datasets and independent search topology."""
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


def validate(phase: str) -> dict:
    if phase not in {"p112", "p113"}:
        raise ValueError("unknown phase")
    data = ROOT / "fixtures" / f"datasets_{phase}"
    lock = validate_dataset(data)
    expected_count = 5 if phase == "p112" else 6
    if (lock["dev_count"], lock["holdout_count"]) != (expected_count, 0):
        raise ValueError("dataset size changed")
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    rows = [json.loads(line) for line in (data / "dev.jsonl").read_text(encoding="utf-8").splitlines()]
    if [row["id"] for row in rows] != [f"{phase}-dev-{i:03d}" for i in range(1, expected_count + 1)]:
        raise ValueError("case IDs changed")
    expected_supported = 8 if phase == "p112" else 7
    expected_proposed = 3 if phase == "p112" else 1
    if sum(row["expected_state"] == "PROPOSED" for row in rows) != expected_proposed:
        raise ValueError("state mix changed")
    supported_top1 = 0
    relations = {}
    for row in rows:
        questions = split_questions(row["text"])
        if len(questions) != 2 or row["question_count"] != 2:
            raise ValueError(f"{row['id']}: question segmentation")
        first = [corpus.search(question, top_k=1)[0] for question in questions]
        snapshot, strategy = select_retrieval_hits(corpus, row["text"], questions, focused=True, top_k=3)
        if strategy != "question-top1-v1" or len(snapshot) != 2:
            raise ValueError(f"{row['id']}: top1 collision")
        for index, (gold, hit) in enumerate(zip(row["question_evidence"], first, strict=True)):
            status = row["expected_questions"][index]["status"]
            if gold["index"] != index:
                raise ValueError("gold index changed")
            if status == "SUPPORTED":
                if gold["refs"] != [{"doc_id": hit.doc_id, "section_id": hit.section_id}]:
                    raise ValueError(f"{row['id']}: supported top1 differs from gold")
                supported_top1 += 1
            elif status != "UNSUPPORTED" or gold["refs"]:
                raise ValueError(f"{row['id']}: unsupported gold invalid")
        relation = ("same" if corpus.get_section(first[0].doc_id, first[0].section_id).document_category ==
                    corpus.get_section(first[1].doc_id, first[1].section_id).document_category else "different")
        relations[row["id"]] = relation
    if supported_top1 != expected_supported:
        raise ValueError("supported count changed")
    if phase == "p113" and list(relations.values()) != ["different"] * 3 + ["same"] * 3:
        raise ValueError("category topology changed")
    history = [(path, json.loads(line)) for path in (ROOT / "fixtures").glob("datasets*/**/*.jsonl")
               if not any(f"datasets_{name}" in str(path) for name in ("p112", "p113", "p114", "p115"))
               for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for field in ("id", "template_id"):
        if {row[field] for row in rows} & {item.get(field) for _, item in history}:
            raise ValueError(f"historical {field} overlap")
    def normalized(item: dict) -> str:
        return " ".join(str(item.get("text") or item.get("question") or "").split())
    if {normalized(row) for row in rows} & {normalized(item) for _, item in history}:
        raise ValueError("historical text overlap")
    other_phase = "p113" if phase == "p112" else "p112"
    other_rows = [json.loads(line) for line in (ROOT / "fixtures" / f"datasets_{other_phase}" / "dev.jsonl")
                  .read_text(encoding="utf-8").splitlines()]
    if any({row[field] for row in rows} & {item[field] for item in other_rows}
           for field in ("id", "template_id")) or {normalized(row) for row in rows} & {
            normalized(item) for item in other_rows}:
        raise ValueError("P11.2/P11.3 exact overlap")
    best = max((_lexical_similarity(row["text"], str(item.get("text") or item.get("question") or "")),
                row["id"], item.get("id"), str(path.relative_to(ROOT)))
               for row in rows for path, item in history)
    cross_best = max((_lexical_similarity(row["text"], item["text"]), row["id"], item["id"])
                     for row in rows for item in other_rows)
    return {"phase": phase, "dataset_sha256": lock["manifest"]["splits"]["dev"]["sha256"],
            "historical_rows": len(history), "supported_top1": supported_top1,
            "category_relations": relations, "max_historical_similarity": best,
            "max_cross_phase_similarity": cross_best,
            "corpus_fingerprint": corpus.fingerprint}


if __name__ == "__main__":
    print(json.dumps([validate(phase) for phase in ("p112", "p113")], ensure_ascii=False, indent=2))
