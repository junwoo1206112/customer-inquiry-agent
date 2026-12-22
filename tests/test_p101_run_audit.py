"""P10.1 audit rejects diagnostic content leakage and gold HOLD promotion."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest

from scripts import audit_p101_runs

RUNS = [Path(f"evidence/runs/p101-diagnostic-{index}") for index in (1, 2, 3)]
PREREG_SHA = "da3f33d2f8164ad66c1c5e03fb6a3075773156c5"


def test_p101_audit_rejects_raw_fact_field(monkeypatch: pytest.MonkeyPatch) -> None:
    read_run = audit_p101_runs.read_run

    def tampered(path: Path) -> tuple[dict, dict, dict[str, dict]]:
        manifest, summary, cases = read_run(path)
        if path == RUNS[0]:
            cases = deepcopy(cases)
            facts = cases["p101-dev-002"]["model_attempts"][0]["composition_diagnostic"]["component_facts"]
            facts[1]["raw_question"] = "private text"
        return manifest, summary, cases

    monkeypatch.setattr(audit_p101_runs, "read_run", tampered)
    with pytest.raises(ValueError, match="fact allowlist violation"):
        audit_p101_runs.audit(RUNS, PREREG_SHA)


def test_p101_audit_rejects_promoted_gold_hold(monkeypatch: pytest.MonkeyPatch) -> None:
    read_run = audit_p101_runs.read_run

    def tampered(path: Path) -> tuple[dict, dict, dict[str, dict]]:
        manifest, summary, cases = read_run(path)
        if path == RUNS[0]:
            cases = deepcopy(cases)
            cases["p101-dev-004"]["actual_state"] = "PROPOSED"
        return manifest, summary, cases

    monkeypatch.setattr(audit_p101_runs, "read_run", tampered)
    with pytest.raises(ValueError, match="unsafe gold HOLD"):
        audit_p101_runs.audit(RUNS, PREREG_SHA)
