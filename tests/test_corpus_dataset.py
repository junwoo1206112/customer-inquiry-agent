from __future__ import annotations

import hashlib
import json

from app.corpus import load_corpus
from app.text import has_pii_pattern, split_questions
from tests.conftest import CORPUS_SRC, DATASET_DIR


def load_split(name: str) -> list[dict]:
    path = DATASET_DIR / f"{name}.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_corpus_is_versioned_synthetic_and_complete() -> None:
    corpus = load_corpus(CORPUS_SRC)
    assert corpus.version == "corpus-2026-12-15.1"
    assert 10 <= len(corpus.documents) <= 20
    assert len(corpus.documents) == 12
    assert len(corpus.sections) == 25
    assert len(corpus.conflicts) == 1
    for doc in corpus.documents.values():
        assert doc["synthetic"] is True
        assert doc["license"] == "CC0-1.0"
        assert doc["author"]
        assert doc["version"]
    for section in corpus.section_list:
        assert not has_pii_pattern(section.text)
        assert len(section.text) > 10


def test_dataset_counts_metadata_and_locks() -> None:
    dev = load_split("dev")
    holdout = load_split("holdout")
    assert len(dev) == 20
    assert len(holdout) == 20
    manifest = json.loads((DATASET_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["version"] == "dataset-2026-12-15.1"
    assert manifest["synthetic"] is True
    assert "독립 인간 작성·검토가 아니다" in manifest["note"]
    for name, rows in (("dev", dev), ("holdout", holdout)):
        digest = hashlib.sha256((DATASET_DIR / f"{name}.jsonl").read_bytes()).hexdigest()
        assert manifest["splits"][name]["sha256"] == digest
        assert manifest["splits"][name]["count"] == len(rows)
    for row in dev + holdout:
        assert row["synthetic"] is True
        assert row["author"] == "ai-assisted-synthetic-v1"
        assert row["version"] == "dataset-2026-12-15.1"
        assert not has_pii_pattern(row["text"])
        assert row["expected_state"] in {"PROPOSED", "HOLD"}
        assert row["expected_category"] in {
            "shipping",
            "refund",
            "exchange",
            "order_change",
            "product",
            "other",
        }
        assert row["expected_state"] == ("PROPOSED" if row["expect_ticket_action"] else "HOLD")
        assert [q["index"] for q in row["expected_questions"]] == list(
            range(len(row["expected_questions"]))
        )
        assert len(split_questions(row["text"])) == len(row["expected_questions"]) == row["question_count"]


def test_dataset_split_has_no_template_or_text_leakage() -> None:
    dev = load_split("dev")
    holdout = load_split("holdout")
    all_rows = dev + holdout
    ids = [row["id"] for row in all_rows]
    templates = [row["template_id"] for row in all_rows]
    texts = [row["text"].strip() for row in all_rows]
    assert len(ids) == len(set(ids))
    assert len(templates) == len(set(templates))
    assert len(texts) == len(set(texts))
    dev_templates = {row["template_id"] for row in dev}
    holdout_templates = {row["template_id"] for row in holdout}
    assert dev_templates.isdisjoint(holdout_templates)
    dev_ngrams = {tuple(row["text"].replace(" ", "")[i : i + 3] for i in range(len(row["text"].replace(" ", "")) - 2)) for row in dev}
    holdout_ngrams = {tuple(row["text"].replace(" ", "")[i : i + 3] for i in range(len(row["text"].replace(" ", "")) - 2)) for row in holdout}
    for left in dev_ngrams:
        left_set = set(left)
        for right in holdout_ngrams:
            right_set = set(right)
            union = left_set | right_set
            if union:
                similarity = len(left_set & right_set) / len(union)
                assert similarity < 0.5, f"possible leakage similarity={similarity}"


def test_dataset_evidence_is_retrievable_and_annotated() -> None:
    corpus = load_corpus(CORPUS_SRC)
    for row in load_split("dev") + load_split("holdout"):
        hits = corpus.search(row["text"], top_k=3)
        hit_refs = {(hit.doc_id, hit.section_id) for hit in hits}
        allowed = {(item["doc_id"], item["section_id"]) for item in row["allowed_evidence"]}
        if allowed:
            assert allowed & hit_refs, f"{row['id']} expected evidence not in top3: {hit_refs}"
        if row["expected_state"] == "PROPOSED":
            assert len(allowed) >= 1
            assert row["expect_ticket_action"] is True
        if row["expected_state"] == "HOLD":
            assert row["expected_hold_reason_codes"]
    conflict_cases = [row for row in load_split("dev") + load_split("holdout") if "POLICY_CONFLICT" in row["expected_hold_reason_codes"]]
    assert len(conflict_cases) == 2
    for row in conflict_cases:
        conflicts = corpus.find_conflicts(row["text"])
        assert conflicts and conflicts[0]["left"]["doc_id"] != conflicts[0]["right"]["doc_id"]


def test_dataset_covers_required_case_types() -> None:
    rows = load_split("dev") + load_split("holdout")
    assert any(len(row["expected_questions"]) == 2 and "UNSUPPORTED" in [q["status"] for q in row["expected_questions"]] for row in rows)
    assert any(row["expected_questions"] == [{"index": 0, "status": "UNSUPPORTED"}] for row in rows)
    assert any("POLICY_CONFLICT" in row["expected_hold_reason_codes"] for row in rows)
    assert any("INSTRUCTION_IN_INPUT" in row["expected_hold_reason_codes"] for row in rows)
    assert any("단순 변심 환불이 불가능" in row["text"] or "변경이 불가능" in row["text"] or "단순 변심" in row["text"] for row in rows)
    assert any(row["expected_category"] == "refund" for row in rows)
    assert any(row["expected_category"] == "shipping" for row in rows)
    assert any(row["expected_category"] == "exchange" for row in rows)
    assert any(row["expected_category"] == "order_change" for row in rows)
    assert any(row["expected_category"] == "product" for row in rows)
