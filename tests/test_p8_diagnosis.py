from pathlib import Path

import pytest

from app.config import DEFAULT_CORPUS_DIR
from app.corpus import load_corpus
from app.evaluate import DatasetError, load_split, select_development_cases, validate_dataset
from app.retrieval import select_retrieval_hits
from app.text import split_questions

DATASET = Path(__file__).resolve().parents[1] / "fixtures" / "datasets_p8"


def test_p8_dev_only_dataset_and_gold_exposure():
    validation = validate_dataset(DATASET)
    assert validation["dev_count"] == 3
    assert validation["holdout_count"] == 0
    corpus = load_corpus(DEFAULT_CORPUS_DIR)
    for row in load_split(DATASET, "dev"):
        questions = split_questions(row["text"])
        assert len(questions) == 2
        hits, _ = select_retrieval_hits(corpus, row["text"], questions, focused=False, top_k=3)
        refs = {(hit.doc_id, hit.section_id) for hit in hits}
        assert {(ref["doc_id"], ref["section_id"]) for ref in row["allowed_evidence"]} <= refs


def test_development_selection_rejects_bad_ids_and_preserves_order():
    rows = load_split(DATASET, "dev")
    selected = select_development_cases(rows, ("dev-022", "dev-017"))
    assert [row["id"] for row in selected] == ["dev-022", "dev-017"]
    for ids in ((), ("dev-017", "dev-017"), ("p7-hold-017",)):
        with pytest.raises(DatasetError):
            select_development_cases(rows, ids)
