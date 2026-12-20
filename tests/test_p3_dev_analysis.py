"""P3 development diagnosis stays reproducible and honest about missing raw fields."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.analyze_p3_dev import DEFAULT_GOLD, DEFAULT_RUN, analyze


def test_locked_dev_diagnosis_denominators_and_overlapping_reasons() -> None:
    result = analyze()
    assert result["denominators"] == {
        "cases": 20, "expected_executions": 16, "failed_expected_executions": 13,
        "gold_questions": 21, "retrieval_eligible_cases": 18, "presented_citations": 23,
    }
    assert result["totals"]["executed_expected_tickets"] == 3
    assert result["totals"]["retrieval_gold_top3_exposed"] == 18
    overlapping = result["failed_expected_execution_overlapping"]
    assert overlapping["draft_citation_mismatch"] == 8
    assert overlapping["missing_action"] == 6
    assert sum(result["failed_expected_execution_first_blocker"].values()) == 13
    assert sum(overlapping.values()) > 13
    by_id = {case["case_id"]: case for case in result["cases"]}
    assert by_id["dev-002"]["flags"]["draft_citation_mismatch"]
    assert by_id["dev-002"]["flags"]["missing_action"]
    assert by_id["dev-002"]["first_blocker"] == "draft_citation_mismatch"
    assert by_id["dev-017"]["first_blocker"] is None  # Gold HOLD is not an execution failure.


def test_cli_json_is_deterministic(tmp_path: Path) -> None:
    script = Path(__file__).resolve().parents[1] / "scripts/analyze_p3_dev.py"
    first = tmp_path / "first.json"
    second = tmp_path / "second.json"
    for destination in (first, second):
        subprocess.run([sys.executable, str(script), "--output", str(destination)], check=True)
    assert first.read_bytes() == second.read_bytes()
    assert json.loads(first.read_text(encoding="utf-8"))["denominators"]["cases"] == 20


def test_case_id_mismatch_rejected(tmp_path: Path) -> None:
    rows = DEFAULT_RUN.read_text(encoding="utf-8").splitlines()
    run = tmp_path / "cases.jsonl"
    run.write_text("\n".join(rows[1:]) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="case IDs differ"):
        analyze(run=run)
    with pytest.raises(ValueError, match="duplicate case_id"):
        run.write_text("\n".join(rows + [rows[0]]) + "\n", encoding="utf-8")
        analyze(run=run, gold=DEFAULT_GOLD)
