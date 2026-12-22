"""Locked local-model evidence rejects a changed gold/provenance source."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from scripts.audit_p112_p113_runs import audit
from scripts.validate_p112_p113_datasets import validate

ROOT = Path(__file__).resolve().parents[1]


def paths(phase: str) -> list[Path]:
    prefix = "p113-final" if phase == "p113" else "p112"
    return [ROOT / "evidence" / "runs" / f"{prefix}-{variant}-{repeat}"
            for repeat in range(1, 4) for variant in ("baseline", "candidate")]


@pytest.mark.parametrize("phase,expected_sha", [
    ("p112", "24acf5f947c17c64e961cecc46240ac35f0b94ebd59d5764a93abf348faebe06"),
    ("p113", "b68d392322e37ccbb569171ad76f06ca940e6eb4e43728832a0d62d49a25cd27"),
])
def test_locked_dataset_and_raw_audit_are_reproducible(phase, expected_sha):
    assert validate(phase)["dataset_sha256"] == expected_sha
    result = audit(phase, paths(phase))
    assert result["dataset_sha256"] == expected_sha
    assert result["development_gate_passed"] is False
    assert result["safety_stop"] is False


def test_audit_rejects_changed_sandbox_mode(tmp_path):
    source = paths("p113")
    target = tmp_path / "changed-run"
    shutil.copytree(source[0], target)
    manifest_path = target / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sandbox_mode"] = "fixture"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    source[0] = target
    with pytest.raises(ValueError, match="lock/provenance"):
        audit("p113", source)
