"""Committed product runs must retain their locked provenance and safety audit."""

from pathlib import Path

from scripts.analyze_p82_repeats import analyze


def test_committed_p82_product_repetitions_are_consistent():
    root = Path(__file__).resolve().parents[1]
    runs = [root / "evidence" / "runs" / f"p82-dev-repeat-{repeat}" for repeat in (1, 2, 3)]
    audit = analyze(runs, root / "fixtures/datasets_p82")
    assert audit["denominators"] == {"cases": 5, "repetitions": 3, "product_calls": 15,
                                      "ticket_expected_calls": 12}
    assert audit["product"]["chat_timeout_kinds"] == {"read": 9}
    assert audit["product"]["response_or_other_gate_failure_calls"] == 6
    assert audit["product"]["tickets_created"] == 0
    assert audit["product"]["authenticated_validated_post_attempts"] == 0
    assert audit["single_cause_confirmed"] is False
