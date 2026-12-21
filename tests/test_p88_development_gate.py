"""P8.8 feasibility cannot treat a timeout as a completed answer."""

from __future__ import annotations

from scripts.compare_p88_development import development_gate_decision


def test_timeout_hold_is_not_response_gate_evidence():
    decision = development_gate_decision(
        dev021_complete=0, dev023_hold=3, dev023_response_gate_hold=0,
    )
    assert decision == {
        "dev021_candidate_complete_ge_2_of_3": False,
        "dev023_candidate_hold_3_of_3": True,
        "approval_post_ticket_zero": True,
        "dev023_response_gate_hold_observed": 0,
    }
