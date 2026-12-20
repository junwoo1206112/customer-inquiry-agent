"""P3 promotion requires paired audited runs on the new locked holdout."""

import json
import shutil
from pathlib import Path

import pytest

from scripts.compare_p3_runs import compare

ROOT = Path(__file__).resolve().parents[1]
DEV_RUN = ROOT / "evidence" / "runs" / "p2-local-dev-audit"


def _mock_holdout(source: Path, target: Path, *, enabled: bool) -> Path:
    target.mkdir()
    for name in ("manifest.json", "summary.json", "cases.jsonl"):
        shutil.copyfile(source / name, target / name)
    manifest_path = target / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["dataset_split"] = "holdout"
    manifest["grounded_draft_enabled"] = enabled
    manifest["action_retry_enabled"] = False
    manifest["prompt_version"] = "prompt-v7+grounded-draft-v1" if enabled else "prompt-v7"
    manifest["prompt_content_sha256"] = "candidate" if enabled else "baseline"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    summary_path = target / "summary.json"
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    summary["dataset_split"] = "holdout"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False), encoding="utf-8")
    cases_path = target / "cases.jsonl"
    cases = [json.loads(line) for line in cases_path.read_text(encoding="utf-8").splitlines()]
    for case in cases:
        case["split"] = "holdout"
    cases_path.write_text(
        "\n".join(json.dumps(case, ensure_ascii=False) for case in cases) + "\n",
        encoding="utf-8",
    )
    return target


def test_no_gain_does_not_promote(tmp_path):
    baseline = _mock_holdout(DEV_RUN, tmp_path / "baseline", enabled=False)
    candidate = _mock_holdout(DEV_RUN, tmp_path / "candidate", enabled=True)
    result = compare(baseline, candidate)
    assert result["baseline_success"] == result["candidate_success"] == 3
    assert result["gates"]["audited_safety"] is True
    assert result["gates"]["net_success_gain_at_least_4"] is False
    assert result["promote"] is False


def test_legacy_unverified_run_is_rejected(tmp_path):
    old = ROOT / "evidence" / "runs" / "q2-baseline-holdout"
    candidate = _mock_holdout(DEV_RUN, tmp_path / "candidate", enabled=True)
    with pytest.raises(ValueError):
        compare(old, candidate)
