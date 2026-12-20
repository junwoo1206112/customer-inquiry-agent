"""P5 focused retrieval preserves stable refs and the existing gate."""

from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.config import Settings
from app.corpus import RetrievalHit, load_corpus
from app.main import create_app
from app.providers import FixtureProvider
from app.retrieval import select_retrieval_hits
from tests.conftest import CORPUS_SRC, make_settings, valid_response


def test_focused_retrieval_uses_one_unique_top_hit_per_question() -> None:
    corpus = load_corpus(CORPUS_SRC)
    questions = ["배송 상태는 어디서 확인하나요?", "보증 수리는 어떻게 신청하나요?"]
    expected = [corpus.search(question, top_k=1)[0] for question in questions]
    hits, strategy = select_retrieval_hits(
        corpus, " ".join(questions), questions, focused=True, top_k=3
    )
    assert strategy == "question-top1-v1"
    assert [(hit.doc_id, hit.section_id) for hit in hits] == [
        (hit.doc_id, hit.section_id) for hit in expected
    ]
    assert [hit.rank for hit in hits] == [1, 2]
    duplicate, _ = select_retrieval_hits(
        corpus, questions[0] * 2, [questions[0], questions[0]], focused=True, top_k=3
    )
    assert len(duplicate) == 1
    assert duplicate[0].rank == 1


def test_missing_question_result_and_upper_bound_fall_back() -> None:
    hit = RetrievalHit(1, 1.0, "doc", "v1", "section", "title", "quote")

    class StubCorpus:
        def search(self, query: str, top_k: int):
            if query == "unfindable":
                return []
            return [hit]

    corpus = StubCorpus()
    result, strategy = select_retrieval_hits(
        corpus, "whole", ["findable", "unfindable"], focused=True, top_k=3
    )
    assert result == [hit]
    assert strategy == "whole-inquiry-fallback-v1"
    _, strategy = select_retrieval_hits(
        corpus, "whole", ["a", "b", "c", "d"], focused=True, top_k=3
    )
    assert strategy == "whole-inquiry-fallback-v1"
    _, strategy = select_retrieval_hits(
        corpus, "whole", ["a", "b"], focused=True, top_k=1
    )
    assert strategy == "whole-inquiry-fallback-v1"


def test_service_saves_same_focused_snapshot_used_by_gate(tmp_path: Path) -> None:
    question = "배송 상태는 어디에서 확인하나요?"
    provider = FixtureProvider([{
        "match_contains": ["배송 상태"],
        "response": valid_response(
            "faq-shipping-001", "tracking", question_text=question, ref="D1"
        ),
    }])
    settings = make_settings(tmp_path, CORPUS_SRC, focused_retrieval=True)
    client = TestClient(create_app(settings, provider=provider))
    inquiry = client.post("/inquiries", json={"text": question, "synthetic": True}).json()
    result = client.post(f"/inquiries/{inquiry['id']}/propose").json()
    proposal = result["proposal"]
    assert result["inquiry"]["state"] == "PROPOSED"
    assert len(proposal["retrieval_hits"]) == 1
    assert proposal["retrieval_hits"][0]["rank"] == 1
    assert proposal["citations"][0]["valid"] is True


def test_focused_retrieval_is_off_by_default(monkeypatch) -> None:
    monkeypatch.delenv("FOCUSED_RETRIEVAL", raising=False)
    assert Settings.from_env().focused_retrieval is False
    monkeypatch.setenv("FOCUSED_RETRIEVAL", "1")
    assert Settings.from_env().focused_retrieval is True
