"""P3 holdout lock and question-level gold checks."""

import hashlib
import json
import shutil

import pytest

from app.evaluate import DatasetError
from scripts.validate_p3_dataset import P3, validate_p3_dataset


def test_locked_p3_holdout() -> None:
    result = validate_p3_dataset()
    assert result["expected_states"] == {"PROPOSED": 16, "HOLD": 4}
    assert result["max_prior_similarity"] < 0.5
    assert set(result["categories"]) == {"shipping", "refund", "exchange", "order_change", "product", "other"}


def _alter(tmp_path, change):
    destination = tmp_path / "p3"
    shutil.copytree(P3, destination)
    rows = [json.loads(line) for line in (destination / "holdout.jsonl").read_text(encoding="utf-8").splitlines()]
    change(rows)
    holdout = destination / "holdout.jsonl"
    holdout.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")
    manifest_path = destination / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["splits"]["holdout"]["sha256"] = hashlib.sha256(holdout.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return destination


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda rows: rows[0]["question_evidence"][0].update(index=1), "question evidence index"),
        (lambda rows: rows[0]["question_evidence"][0].update(refs=[]), "lacks gold refs"),
        (lambda rows: rows[0]["question_evidence"][0].update(refs=[{"doc_id": "missing", "section_id": "x"}]), "outside allowed evidence"),
        (lambda rows: rows[0].update(text="테스트"), "question count|inapplicable|missing"),
        (lambda rows: rows[0].update(id="q2-hold-001"), "leakage"),
    ],
)
def test_rejects_tampering_even_with_updated_sha(tmp_path, change, message) -> None:
    with pytest.raises(DatasetError, match=message):
        validate_p3_dataset(_alter(tmp_path, change))


def test_rejects_manifest_sha_tampering(tmp_path) -> None:
    destination = tmp_path / "p3"
    shutil.copytree(P3, destination)
    manifest_path = destination / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["splits"]["holdout"]["sha256"] = "0" * 64
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(DatasetError, match="sha256"):
        validate_p3_dataset(destination)
