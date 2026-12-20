"""P7 synthetic holdout distribution, locks, gold, and leakage regression."""

import hashlib
import json
import shutil

import pytest

from app.evaluate import DatasetError
from scripts.validate_p7_dataset import P7, SEARCH, validate_p7_dataset


def test_locked_holdout() -> None:
    result = validate_p7_dataset()
    assert result["expected_states"] == {"PROPOSED": 16, "HOLD": 4}
    assert result["single_question_count"] == 12
    assert result["multi_question_count"] == 8
    assert len(result["categories"]) == 6
    assert result["max_prior_similarity"] < 0.5
    assert result["max_internal_similarity"] < 0.5
    assert result["max_content_word_overlap"] < 0.65
    assert len(result["nearest_prior_by_content_words"]) == 20
    assert SEARCH.is_file()


def changed(tmp_path, mutate):
    target = tmp_path / "p7"
    shutil.copytree(P7, target)
    path = target / "holdout.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    mutate(rows)
    path.write_bytes(("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows)).encode("utf-8"))
    manifest_path = target / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["splits"]["holdout"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return target


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda rows: rows[0]["question_evidence"][0].update(refs=[]), "lacks gold refs"),
        (lambda rows: rows[0]["question_evidence"][0].update(index=1), "question evidence index"),
        (lambda rows: rows[0].update(id="p5-hold-001"), "leakage"),
        (lambda rows: rows[0].update(template_id="template-p5-001-v1"), "leakage"),
        (lambda rows: rows[0].update(text="배송 상태와 송장 번호는 어디에서 확인하나요?"), "leakage|3-gram"),
        (lambda rows: rows[0].update(allowed_evidence=[{"doc_id": "unknown", "section_id": "unknown"}]), "question ref outside allowed evidence|missing or inapplicable"),
    ],
)
def test_rejects_mutated_gold_or_leakage(tmp_path, mutate, message) -> None:
    with pytest.raises(DatasetError, match=message):
        validate_p7_dataset(changed(tmp_path, mutate))


def test_rejects_unlocked_bytes(tmp_path) -> None:
    target = tmp_path / "p7"
    shutil.copytree(P7, target)
    path = target / "holdout.jsonl"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    with pytest.raises(DatasetError, match="LF UTF-8 JSONL"):
        validate_p7_dataset(target)


def test_dev_is_exact_original_copy(tmp_path) -> None:
    target = tmp_path / "p7"
    shutil.copytree(P7, target)
    path = target / "dev.jsonl"
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(DatasetError, match="sha256"):
        validate_p7_dataset(target)
