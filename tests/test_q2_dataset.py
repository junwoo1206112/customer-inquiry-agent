import hashlib
import json
import shutil

import pytest

from app.evaluate import DatasetError
from scripts.validate_q2_dataset import OLD, Q2, validate_q2_dataset


def test_q2_lock_and_prior_separation():
    result = validate_q2_dataset()
    assert (result["dev_count"], result["holdout_count"]) == (20, 40)
    assert result["expected_states"] == {"PROPOSED": 32, "HOLD": 8}
    assert result["max_q2_prior_similarity"] < 0.5


def test_changed_row_breaks_manifest_lock(tmp_path):
    copy = tmp_path / "q2"
    shutil.copytree(Q2, copy)
    path = copy / "holdout.jsonl"
    path.write_bytes(path.read_bytes().replace(b"q2-hold-001", b"q2-hold-999", 1))
    with pytest.raises(DatasetError, match="sha256"):
        validate_q2_dataset(copy)


def test_unretrievable_gold_rejected_after_relocking(tmp_path):
    copy = tmp_path / "q2"
    shutil.copytree(Q2, copy)
    path = copy / "holdout.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    proposed = next(row for row in rows if row["expected_state"] == "PROPOSED")
    proposed["allowed_evidence"] = [{"doc_id": "missing", "section_id": "missing"}]
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    manifest_path = copy / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["splits"]["holdout"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(DatasetError, match="gold evidence"):
        validate_q2_dataset(copy)


@pytest.mark.parametrize(
    ("field", "source"), [("id", "dev"), ("template_id", "holdout"), ("text", "holdout")]
)
def test_prior_leakage_rejected_even_after_relocking(tmp_path, field, source):
    copy = tmp_path / "q2"
    shutil.copytree(Q2, copy)
    old = json.loads((OLD / f"{source}.jsonl").read_text(encoding="utf-8").splitlines()[0])
    path = copy / "holdout.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    rows[0][field] = old[field]
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
    manifest_path = copy / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["splits"]["holdout"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    with pytest.raises(DatasetError, match="leakage|duplicate"):
        validate_q2_dataset(copy)
