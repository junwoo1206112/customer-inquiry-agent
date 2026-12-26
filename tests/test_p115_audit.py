"""P11.5 locked audit rejects ambiguous structural or provenance evidence."""
from __future__ import annotations

from copy import deepcopy

import pytest

from scripts.audit_p115_runs import isolated_action_screen, validate_diag, validate_reasons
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
