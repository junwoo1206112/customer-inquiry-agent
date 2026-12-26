"""P11.4 diagnostic lock rejects unbounded or ambiguous observations."""
from __future__ import annotations

import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest

from scripts.audit_p114_runs import audit, validate_diag
from scripts.validate_p114_dataset import validate


def _diag() -> dict:
    fact = {"status": "SUPPORTED", "action_state": "matching", "category_relation": "same",
            "evidence_category_relation": "same", "selected_citation": "yes",
            "emitted_citation": "yes"}
    return {"schema_version": 4, "stage": "complete", "question_index": None,
            "component_facts": [fact, deepcopy(fact)]}


def test_p114_dataset_lock_and_topology():
    result = validate()
    assert result["dataset_sha256"] == "2fe089544ef22b3cd085061dba228e2bf59daab5cad9b84502b5eba9c3309312"
    assert result["supported_top1"] == 15
    assert [result["category_relations"][f"p114-dev-{i:03d}"] for i in (8, 9, 10)] == [
        "same", "different", "different"]


@pytest.mark.parametrize("mutation", [
    lambda value: value.update(raw_quote="private"),
    lambda value: value.update(schema_version=2),
    lambda value: value["component_facts"][0].update(emitted_citation="private"),
    lambda value: value["component_facts"][1].update(selected_citation="unknown"),
    lambda value: value["component_facts"].pop(),
])
def test_p114_audit_rejects_unbounded_or_missing_facts(mutation):
    value = _diag()
    mutation(value)
    with pytest.raises(ValueError):
        validate_diag(value, None)


def test_p114_complete_requires_no_model_error():
    with pytest.raises(ValueError):
        validate_diag(_diag(), "MODEL_INVALID_JSON")


def test_p114_inner_timeout_is_reportable_as_missing_facts():
    value = {"schema_version": 4, "stage": "inner_timeout", "question_index": 0,
             "component_facts": []}
    stage, facts = validate_diag(value, "MODEL_TIMEOUT")
    assert stage == "inner_timeout"
    assert len(facts) == 2 and all(fact["status"] == "unknown" for fact in facts)


def _runs() -> list[Path]:
    root = Path(__file__).resolve().parents[1]
    return [root / "evidence" / "runs" / f"p114-final-{i}" for i in range(1, 4)]


def test_p114_locked_raw_audit_reproduces_gate():
    result = audit(_runs(), "ac5e946991770c57b0a5e24882cfe14cff2d5716")
    assert result["diagnostic_accepted"] is True
    assert result["totals"]["safe_gold_hold"] == 15
    assert result["totals"]["verified_tickets"] == 3
    assert result["single_cause_structural_screens"] == {
        "status_two_cases_three_repeats": False,
        "action_two_cases_three_repeats": False,
        "citation_two_cases_three_repeats": False,
    }


def test_p114_audit_rejects_changed_provenance(tmp_path):
    paths = _runs()
    target = tmp_path / "changed-run"
    shutil.copytree(paths[0], target)
    manifest_path = target / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sandbox_mode"] = "fixture"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    paths[0] = target
    with pytest.raises(ValueError, match="run lock/provenance"):
        audit(paths, "ac5e946991770c57b0a5e24882cfe14cff2d5716")
