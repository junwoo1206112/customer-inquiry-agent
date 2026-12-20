"""Question-level model citations use gold sections, not case-level topic overlap."""

from app.corpus import load_corpus
from app.evaluate import score_question_citations
from tests.conftest import CORPUS_SRC


def test_question_citations_score_selected_refs_per_question():
    corpus = load_corpus(CORPUS_SRC)
    selected = {
        "0": [
            {"doc_id": "faq-shipping-001", "section_id": "tracking", "valid": True},
            {"doc_id": "faq-shipping-001", "section_id": "delivery-time", "valid": True},
        ],
        "1": [{"doc_id": "faq-shipping-001", "section_id": "tracking", "valid": True}],
    }
    gold = [
        {"index": 0, "refs": [{"doc_id": "faq-shipping-001", "section_id": "tracking"}]},
        {"index": 1, "refs": []},
    ]
    scored = score_question_citations(selected, gold, corpus, "배송 상태는 어디서 보나요?")
    assert scored["appropriate"] == 1
    assert scored["presented"] == 3
    assert scored["by_question"][0]["appropriate"] == 1
    assert scored["by_question"][1]["appropriate"] == 0
