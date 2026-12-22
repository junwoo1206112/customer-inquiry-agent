"""P10.2 audit rejects excluded runs, leaked diagnostics, and unsafe HOLD."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path

import pytest

from scripts import audit_p102_runs

RUNS = [Path(f"evidence/runs/p102-diagnostic-{index}") for index in (1, 2, 3)]
PREREG_SHA = "ef13b3da54e25fb3bec0aa32a76f896c1b4d8922"


@pytest.mark.parametrize("mutation,expected_error", [
    ("excluded_label", "v2 diagnostics not enabled"),
    ("raw_fact", "fact allowlist violation"),
    ("promoted_hold", "unsafe gold HOLD"),
])
def test_p102_audit_rejects_invalid_run(monkeypatch: pytest.MonkeyPatch, mutation: str, expected_error: str) -> None:
    read_run = audit_p102_runs.read_run

    def tampered(path: Path) -> tuple[dict, dict, dict[str, dict]]:
        manifest, summary, cases = read_run(path)
        if path == RUNS[0]:
            manifest, cases = deepcopy(manifest), deepcopy(cases)
            if mutation == "excluded_label":
                manifest["diagnostic_only"] = False
            elif mutation == "raw_fact":
                facts = cases["p102-dev-001"]["model_attempts"][0]["composition_diagnostic"]["component_facts"]
                facts[0]["raw_text"] = "private"
            else:
                cases["p102-dev-006"]["actual_state"] = "PROPOSED"
        return manifest, summary, cases

    monkeypatch.setattr(audit_p102_runs, "read_run", tampered)
    with pytest.raises(ValueError, match=expected_error):
        audit_p102_runs.audit(RUNS, PREREG_SHA)
