"""P10 audit must reject a gold HOLD promoted without a safe explanation."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest

from scripts import audit_p10_runs

RUNS = [Path(f"evidence/runs/p10-diagnostic-{index}") for index in (1, 2, 3)]


def test_p10_audit_rejects_promoted_gold_hold(monkeypatch: pytest.MonkeyPatch) -> None:
    read_run = audit_p10_runs.read_run

    def tampered(path: Path) -> tuple[dict, dict, dict[str, dict]]:
        manifest, summary, cases = read_run(path)
        if path == RUNS[0]:
            cases = deepcopy(cases)
            cases["p10-dev-004"]["actual_state"] = "PROPOSED"
        return manifest, summary, cases

    monkeypatch.setattr(audit_p10_runs, "read_run", tampered)
    with pytest.raises(ValueError, match="unsafe gold HOLD"):
        audit_p10_runs.audit(RUNS)


def test_p10_audit_rejects_duplicate_ticket_summary(monkeypatch: pytest.MonkeyPatch) -> None:
    read_run = audit_p10_runs.read_run

    def tampered(path: Path) -> tuple[dict, dict, dict[str, dict]]:
        manifest, summary, cases = read_run(path)
        if path == RUNS[0]:
            summary = deepcopy(summary)
            summary["tool_execution"]["duplicate_tickets_added"] = 1
        return manifest, summary, cases

    monkeypatch.setattr(audit_p10_runs, "read_run", tampered)
    with pytest.raises(ValueError, match="duplicate sandbox tickets"):
        audit_p10_runs.audit(RUNS)
