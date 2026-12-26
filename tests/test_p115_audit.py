"""P11.5 locked audit rejects ambiguous structural or provenance evidence."""
from __future__ import annotations

import json
import shutil
from copy import deepcopy
from pathlib import Path

import pytest

from scripts.audit_p115_runs import audit, isolated_action_screen, validate_diag, validate_reasons
from scripts.validate_p115_dataset import validate


def _fact(status="SUPPORTED", action="matching", full_hit="yes"):
    return {"status": status, "action_state": action, "category_relation": "same",
            "evidence_category_relation": "same", "selected_citation": "yes",
            "emitted_citation": "yes", "selected_full_hit": full_hit,
            "question_text_matches": "yes"}


def test_p115_dataset_has_new_locked_targets_and_full_gold_top1():
    result = validate()
    assert result["supported_top1"] == 10
    assert result["historical_rows"] >= 349
    assert result["dataset_sha256"] == "a9c158024a0b149efda89c41f5e320e43f4ed422f63db535c6a262aa37500db1"


def test_p115_v5_requires_bounded_complete_facts():
    diag = {"schema_version": 5, "stage": "action_contract", "question_index": 1,
            "component_facts": [_fact(), _fact(action="absent")]}
    assert validate_diag(diag, "MODEL_INVALID_JSON")[0] == "action_contract"
    for changed in (
        {**diag, "schema_version": 4},
        {**diag, "component_facts": [_fact()]},
        {**diag, "component_facts": [{**_fact(), "selected_full_hit": "private text"}, _fact()]},
        {**diag, "component_facts": [{**_fact(), "quote": "raw"}, _fact()]},
    ):
        with pytest.raises(ValueError):
            validate_diag(changed, "MODEL_INVALID_JSON")
    missing = deepcopy(diag)
    missing["stage"] = "inner_timeout"
    missing["component_facts"] = []
    _, facts = validate_diag(missing, "MODEL_TIMEOUT")
    assert all(fact["selected_full_hit"] == "unknown" for fact in facts)


def test_p115_target_screen_rejects_mixed_failure_and_control():
    facts = [_fact(), _fact(action="absent")]
    assert isolated_action_screen("p115-dev-001", "action_contract", 1, facts, ["SUPPORTED"] * 2)
    assert not isolated_action_screen("p115-dev-003", "action_contract", 1, facts, ["SUPPORTED"] * 2)
    for changed in (
        [_fact(status="UNSUPPORTED"), facts[1]],
        [_fact(action="absent"), facts[1]],
        [_fact(), _fact(action="absent", full_hit="no")],
        [{**_fact(), "category_relation": "different"}, facts[1]],
        [{**_fact(), "emitted_citation": "no"}, facts[1]],
        [{**_fact(), "question_text_matches": "no"}, facts[1]],
    ):
        assert not isolated_action_screen("p115-dev-001", "action_contract", 1, changed, ["SUPPORTED"] * 2)
    assert not isolated_action_screen("p115-dev-001", "complete", 1, facts, ["SUPPORTED"] * 2)
    assert not isolated_action_screen("p115-dev-001", "action_contract", 0, facts, ["SUPPORTED"] * 2)


def test_p115_audit_reason_output_rejects_free_text():
    assert validate_reasons(["QUESTION_UNSUPPORTED"]) == ["QUESTION_UNSUPPORTED"]
    with pytest.raises(ValueError):
        validate_reasons(["QUESTION_UNSUPPORTED", "mailto:secret@example.com"])


def _runs() -> list[Path]:
    root = Path(__file__).resolve().parents[1]
    return [root / "evidence" / "runs" / f"p115-final-{i}" for i in range(1, 4)]


def test_p115_locked_raw_audit_reproduces_failed_cause_gate():
    result = audit(_runs(), "57ade747c315f6b36dbf6e90b9b5366e695814b0")
    assert result["checks"]["safe_gold_hold_6_of_6"] is True
    assert result["checks"]["correct_hold_reason_6_of_6"] is False
    assert result["checks"]["supported_controls_ticket_6_of_6"] is False
    assert result["per_case"]["p115-dev-001"]["isolated_action"] == 0
    assert result["per_case"]["p115-dev-002"]["isolated_action"] == 3
    assert result["single_cause_structural_screens"]["two_preassigned_targets_three_repeats"] is False
    assert result["diagnostic_accepted"] is False


def test_p115_audit_rejects_changed_manifest_digest(tmp_path):
    paths = _runs()
    target = tmp_path / "changed-run"
    shutil.copytree(paths[0], target)
    manifest_path = target / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["model_digest"] = "synthetic-altered-digest"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    paths[0] = target
    with pytest.raises(ValueError, match="model settings differ from registration"):
        audit(paths, "57ade747c315f6b36dbf6e90b9b5366e695814b0")
