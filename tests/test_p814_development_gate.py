from scripts.compare_p814_composition import development_decision


def test_development_gate_requires_both_cases_latency_and_safety():
    assert all(development_decision({"dev-021": 2, "dev-023": 2}, 119999, True).values())
    assert not all(development_decision({"dev-021": 2, "dev-023": 1}, 119999, True).values())
    assert not all(development_decision({"dev-021": 2, "dev-023": 2}, 120000, True).values())
    assert not all(development_decision({"dev-021": 2, "dev-023": 2}, 1000, False).values())
