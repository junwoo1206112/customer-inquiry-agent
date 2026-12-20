from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.corpus import load_corpus
from scripts.evaluate_p3_search import CORPUS, DATASET, evaluate, load_locked_dataset


def test_locked_question_level_dataset_and_metrics() -> None:
    corpus = load_corpus(CORPUS)
    manifest, rows = load_locked_dataset(DATASET, corpus)
    assert len(rows) == manifest["count"] == 25
    assert len({ref["doc_id"] for row in rows for ref in row["gold_sections"]}) == len(corpus.documents)
    assert {row["answerability"] for row in rows} == {"supported", "unsupported", "conflict"}
    result = evaluate()
    assert result["question_count"] == len(result["cases"]) == 25
    assert result["recall_at_3"]["denominator"] == 22
    assert result["excluded_from_recall"] == {"unsupported": 2, "conflict": 1}
    assert result["recall_at_3"]["numerator"] == sum(case["recall_at_3_hit"] is True for case in result["cases"])
    assert result["model_citations_evaluated"] is False
    assert result["retrieval_candidate_appropriateness"]["numerator"] == sum(case["appropriate_retrieval_candidates"] for case in result["cases"])
    assert result["retrieval_candidate_appropriateness"]["denominator"] == sum(case["retrieval_candidate_count"] for case in result["cases"])
    for case in result["cases"]:
        assert len(case["retrieved_top3"]) <= 3
        assert len(case["retrieved_candidates"]) == len(case["retrieved_top3"])


def test_sha_lock_rejects_question_change(tmp_path: Path) -> None:
    for name in ("manifest.json", "questions.jsonl"):
        (tmp_path / name).write_bytes((DATASET / name).read_bytes())
    question_path = tmp_path / "questions.jsonl"
    question_path.write_bytes(question_path.read_bytes().replace(b"p3s-001", b"p3s-999", 1))
    with pytest.raises(ValueError, match="SHA-256"):
        load_locked_dataset(tmp_path, load_corpus(CORPUS))


def test_annotation_tamper_rejected_even_with_relocked_sha(tmp_path: Path) -> None:
    rows = [json.loads(line) for line in (DATASET / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    rows[0]["citation_annotations"][0]["appropriate"] = False
    raw = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()
    (tmp_path / "questions.jsonl").write_bytes(raw)
    manifest = json.loads((DATASET / "manifest.json").read_text(encoding="utf-8"))
    import hashlib
    manifest["sha256"] = hashlib.sha256(raw).hexdigest()
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="incorrect citation annotation"):
        load_locked_dataset(tmp_path, load_corpus(CORPUS))


def test_recall_does_not_require_gold_in_top3(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.corpus import Corpus

    monkeypatch.setattr(Corpus, "search", lambda self, query, top_k=3: [])
    result = evaluate()
    assert result["recall_at_3"] == {"numerator": 0, "denominator": 22, "value": 0.0}
    assert result["retrieval_candidate_appropriateness"]["denominator"] == 0
