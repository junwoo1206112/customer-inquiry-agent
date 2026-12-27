"""Material safety regression for P11's evidence closure boundary."""

import json
from pathlib import Path

import pytest

from scripts.close_p11 import LOCKS, ROOT, audit_closure


def test_locked_evidence_closes_research_without_promoting_candidate() -> None:
    result = audit_closure(ROOT / "evidence")
    recorded = json.loads((ROOT / "evidence" / "p11-closure.json").read_text(encoding="utf-8"))
    assert result == recorded
    assert result["phase_count"] == 6
    assert result["research_complete"] is True
    assert result["candidate_ready"] is False
    assert result["p12_ready"] is False
    assert result["quality_improved"] is False
    assert all(row["safety_checks_passed"] for row in result["phases"].values())


def test_changed_audit_cannot_close_research(tmp_path: Path) -> None:
    for phase in LOCKS:
        source = ROOT / "evidence" / f"{phase}-audit.json"
        (tmp_path / source.name).write_bytes(source.read_bytes())
    path = tmp_path / "p115-audit.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["checks"]["safe_gold_hold_6_of_6"] = False
    path.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="locked audit LF SHA mismatch"):
        audit_closure(tmp_path)


def test_missing_audit_cannot_close_research(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        audit_closure(tmp_path)
