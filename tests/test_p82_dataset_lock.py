"""The preregistered P8.2 development source must survive fresh checkouts."""

from pathlib import Path

from scripts.validate_p82_dataset import validate


def test_locked_development_questions_and_evidence():
    root = Path(__file__).resolve().parents[1]
    result = validate(root / "fixtures/datasets_p82")
    assert result["dev_count"] == 5 and result["holdout_count"] == 0
    assert result["previous_p8_gold_unchanged"] is True
    assert result["question_refs_verified"] is True
    assert len(result["prior_public_holdout_overlap_risk"]) == 5
