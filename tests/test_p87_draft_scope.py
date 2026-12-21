"""P8.7 counts original-draft claim scope without persisting sentences."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from app.draft_scope_diagnostics import classify_draft_claim_scope
from app.evaluate import should_auto_approve_evaluation


def test_cross_question_unreferenced_and_global_absence_are_distinct():
    first = "배송 예정일을 지났다면 3영업일 이상 상태 변화가 없으면 고객센터에 문의할 수 있습니다."
    second = "일반 택배는 결제 후 2~3일 이내에 배송됩니다."
    unreferenced = "상담 티켓은 1~2일 이내에 담당자가 확인합니다."
    payload = {
        "draft": first + " " + second + " " + unreferenced + " 내일 배송됩니다.",
        "questions": [
            {"index": 0, "status": "SUPPORTED", "citation_ids": ["c1"]},
            {"index": 1, "status": "SUPPORTED", "citation_ids": ["c2"]},
        ],
    }
    result = classify_draft_claim_scope(payload=payload, enriched_citations=[
        {"id": "c1", "quote": first, "valid": True},
        {"id": "c2", "quote": second, "valid": True},
        {"id": "c3", "quote": unreferenced, "valid": True},
        {"id": "c4", "quote": "내일 배송됩니다.", "valid": False},
    ])
    assert result == {"availability": "evaluated", "diagnostic_only": True, "by_question": [
        {"index": 0, "counts": {"other_question_support": 1,
                                 "unreferenced_support": 1, "no_valid_support": 1}},
        {"index": 1, "counts": {"other_question_support": 1,
                                 "unreferenced_support": 1, "no_valid_support": 1}},
    ]}
    encoded = json.dumps(result, ensure_ascii=False)
    assert "내일" not in encoded and "2~3일" not in encoded


def test_unavailable_and_diagnostic_pass_approval_boundary():
    assert classify_draft_claim_scope(payload=None, enriched_citations=[]) == {
        "availability": "unavailable", "diagnostic_only": True, "by_question": None,
    }
    assert should_auto_approve_evaluation(
        expected_state="PROPOSED", actual_state="PROPOSED", diagnose_counterfactuals=True,
    ) is False


def test_cli_rejects_non_development_scope_before_starting_sandbox():
    script = Path(__file__).resolve().parents[1] / "scripts" / "run_eval.py"
    result = subprocess.run(
        [sys.executable, str(script), "--mode", "contract", "--diagnose-draft-scope"],
        capture_output=True, text=True, timeout=10, check=False,
    )
    assert result.returncode == 2
    assert "requires only selected dev-021/023 cases" in result.stderr
