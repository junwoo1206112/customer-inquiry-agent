"""P8.9 locks the one retrieval intervention and its development threshold."""

from __future__ import annotations

from pathlib import Path

from app.corpus import load_corpus
from app.evaluate import load_split
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from scripts.compare_p89_retrieval import SNAPSHOTS, development_gate_decision

ROOT = Path(__file__).resolve().parents[1]


def test_locked_development_retrieval_snapshots_and_gold_exposure():
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    rows = {row["id"]: row for row in load_split(ROOT / "fixtures" / "datasets_p82", "dev")}
    for case_id in ("dev-021", "dev-023"):
        row = rows[case_id]
        for arm, focused in (("baseline", False), ("candidate", True)):
            hits, _ = select_retrieval_hits(
                corpus, row["text"], split_questions(row["text"]), focused=focused, top_k=3,
            )
            assert tuple(hit.section_id for hit in hits) == SNAPSHOTS[case_id][arm]
            if focused:
                exposed = {(hit.doc_id, hit.section_id) for hit in hits}
                assert all(any((ref["doc_id"], ref["section_id"]) in exposed
                               for ref in question["refs"])
                           for question in row["question_evidence"])


def test_search_exposure_or_one_case_alone_cannot_start_p9():
    assert development_gate_decision(dev021_complete=3, dev023_complete=0) == {
        "dev021_candidate_complete_ge_2_of_3": True,
        "dev023_candidate_complete_ge_2_of_3": False,
        "approval_post_ticket_zero": True,
    }
    assert development_gate_decision(dev021_complete=2, dev023_complete=2)[
        "dev023_candidate_complete_ge_2_of_3"
    ] is True
