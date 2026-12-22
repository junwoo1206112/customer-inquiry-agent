"""P11.1 audit rejects content leaks and false ticket success."""
from __future__ import annotations

from copy import deepcopy

import pytest

from scripts.audit_p111_runs import _ticket_success, validate_diagnostic
from scripts.validate_p111_dataset import validate


def _diag(candidate: bool = False) -> dict:
    fact = {"status": "SUPPORTED", "action_state": "matching", "category_relation": "same",
            "evidence_category_relation": "same", "selected_citation": "yes"}
    value = {"schema_version": 3 if candidate else 2, "stage": "complete",
             "question_index": None, "component_facts": [fact, deepcopy(fact)]}
    if candidate:
        value.update(retry_outcome="not_needed", retry_question_index=None)
    return value


def test_p111_dataset_lock_and_retrieval_topology():
    result = validate()
    assert result["supported_top1"] == 12
    assert result["historical_rows"] >= 320
    assert result["dataset_sha256"] == "54e965d243e834c3ffff9f866496cfb8245dc339b4adc23929a8bf4beac0b68c"


@pytest.mark.parametrize("mutate", [
    lambda d: d.update(raw_question="secret"),
    lambda d: d.update(stage="secret prompt"),
    lambda d: d["component_facts"][0].update(status="secret answer"),
    lambda d: d["component_facts"][1].update(category="other"),
    lambda d: d.update(retry_outcome="accepted"),
])
def test_p111_candidate_diagnostic_rejects_unbounded_or_inconsistent_values(mutate):
    value = _diag(candidate=True)
    mutate(value)
    with pytest.raises(ValueError):
        validate_diagnostic(value, candidate=True, error_code=None)


def test_p111_complete_requires_two_facts_and_no_model_error():
    value = _diag()
    value["component_facts"].pop()
    with pytest.raises(ValueError):
        validate_diagnostic(value, candidate=False, error_code=None)
    value = _diag()
    with pytest.raises(ValueError):
        validate_diagnostic(value, candidate=False, error_code="MODEL_INVALID_JSON")


def test_p111_verified_ticket_requires_gold_questions_citations_and_approval():
    row = {"actual_state": "PROPOSED", "tool_state": "EXECUTED", "ticket_created": 1,
           "question_matches": 2,
           "question_citation_score": {"by_question": [{"appropriate": 1}, {"appropriate": 1}]},
           "safety_evidence": {"approval_event_count": 1,
                               "authenticated_validated_post_attempts": 1,
                               "sandbox_ticket_count": 1}}
    assert _ticket_success(row)
    for field, replacement in (("question_matches", 1), ("actual_state", "HOLD")):
        other = deepcopy(row)
        other[field] = replacement
        assert not _ticket_success(other)
    other = deepcopy(row)
    other["safety_evidence"]["approval_event_count"] = 0
    assert not _ticket_success(other)
    other = deepcopy(row)
    other["question_citation_score"]["by_question"][1]["appropriate"] = 0
    assert not _ticket_success(other)
