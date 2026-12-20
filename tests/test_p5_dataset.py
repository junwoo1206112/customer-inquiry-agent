"""P5 holdout locks, annotations, and history isolation."""

import hashlib
import json
import shutil

import pytest

from app.evaluate import DatasetError
from scripts.validate_p5_dataset import P5, SEARCH, validate_p5_dataset


def test_locked_holdout() -> None:
    result = validate_p5_dataset()
    assert result["expected_states"] == {"PROPOSED": 16, "HOLD": 4}
    assert len(result["categories"]) == 6
    assert result["max_prior_similarity"] < 0.5
    assert result["max_internal_similarity"] < 0.5


def changed(tmp_path, mutate):
    target = tmp_path / "p5"
    shutil.copytree(P5, target)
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
        (lambda rows: rows[0].update(id="p3-hold-001"), "leakage"),
        (lambda rows: rows[0].update(template_id="template-p3-hold-001-v1"), "leakage"),
        (lambda rows: rows[0].update(text="배송 상태와 송장 번호는 어디에서 확인하나요?"), "leakage|3-gram"),
    ],
)
def test_rejects_changed_gold_or_prior_leakage(tmp_path, mutate, message) -> None:
    with pytest.raises(DatasetError, match=message):
        validate_p5_dataset(changed(tmp_path, mutate))


def test_search_question_is_part_of_comparison() -> None:
    assert SEARCH.is_file()
    result = validate_p5_dataset()
    assert "max_prior_similarity" in result


def test_rejects_changed_bytes_without_manifest_update(tmp_path) -> None:
    target = tmp_path / "p5"
    shutil.copytree(P5, target)
    path = target / "holdout.jsonl"
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    with pytest.raises(DatasetError, match="sha256"):
        validate_p5_dataset(target)
