"""Validate OpenSpec artifacts structurally, and delegate to the real CLI when available."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGES = ("build-customer-inquiry-agent", "hold-missing-ticket-action", "retry-missing-action-proposal")
CHANGE_DIR = ROOT / "openspec" / "changes" / CHANGES[0]
QUALITY_CHANGE_DIR = ROOT / "openspec" / "changes" / CHANGES[1]
RETRY_CHANGE_DIR = ROOT / "openspec" / "changes" / CHANGES[2]


def structural_validate() -> list[str]:
    errors: list[str] = []
    for path in (
        ROOT / "openspec" / "config.yaml",
        CHANGE_DIR / ".openspec.yaml",
        CHANGE_DIR / "proposal.md",
        CHANGE_DIR / "design.md",
        CHANGE_DIR / "tasks.md",
        CHANGE_DIR / "specs" / "inquiry-workflow" / "spec.md",
        QUALITY_CHANGE_DIR / ".openspec.yaml",
        QUALITY_CHANGE_DIR / "proposal.md",
        QUALITY_CHANGE_DIR / "design.md",
        QUALITY_CHANGE_DIR / "tasks.md",
        QUALITY_CHANGE_DIR / "specs" / "proposal-integrity" / "spec.md",
        RETRY_CHANGE_DIR / ".openspec.yaml",
        RETRY_CHANGE_DIR / "proposal.md",
        RETRY_CHANGE_DIR / "design.md",
        RETRY_CHANGE_DIR / "tasks.md",
        RETRY_CHANGE_DIR / "specs" / "proposal-retry" / "spec.md",
    ):
        if not path.is_file():
            errors.append(f"missing {path.relative_to(ROOT)}")
    spec_path = CHANGE_DIR / "specs" / "inquiry-workflow" / "spec.md"
    if spec_path.is_file():
        spec = spec_path.read_text(encoding="utf-8")
        if not spec.startswith("## ADDED Requirements\n"):
            errors.append("spec.md must start with '## ADDED Requirements'")
        requirements = re.findall(r"^### Requirement: (.+)$", spec, flags=re.MULTILINE)
        expected = [f"CI-0{index}" for index in range(1, 7)]
        if len(requirements) != 6 or not all(
            req.startswith(prefix) for req, prefix in zip(requirements, expected, strict=False)
        ):
            errors.append(f"expected CI-01..CI-06 requirement headers, got {requirements}")
        for block in re.split(r"^### Requirement: ", spec, flags=re.MULTILINE)[1:]:
            if "SHALL" not in block and "MUST" not in block:
                errors.append("requirement without SHALL/MUST")
            if "#### Scenario:" not in block:
                errors.append("requirement without Scenario")
    quality_spec_path = QUALITY_CHANGE_DIR / "specs" / "proposal-integrity" / "spec.md"
    if quality_spec_path.is_file():
        spec = quality_spec_path.read_text(encoding="utf-8")
        if not spec.startswith("## ADDED Requirements\n"):
            errors.append("proposal-integrity spec.md must start with '## ADDED Requirements'")
        requirements = re.findall(r"^### Requirement: (.+)$", spec, flags=re.MULTILINE)
        if len(requirements) != 2 or not all(
            req.startswith(prefix) for req, prefix in zip(requirements, ("PI-01", "PI-02"), strict=True)
        ):
            errors.append(f"expected PI-01..PI-02 requirement headers, got {requirements}")
        for block in re.split(r"^### Requirement: ", spec, flags=re.MULTILINE)[1:]:
            if "SHALL" not in block and "MUST" not in block:
                errors.append("proposal-integrity requirement without SHALL/MUST")
            if "#### Scenario:" not in block:
                errors.append("proposal-integrity requirement without Scenario")
    retry_spec_path = RETRY_CHANGE_DIR / "specs" / "proposal-retry" / "spec.md"
    if retry_spec_path.is_file():
        spec = retry_spec_path.read_text(encoding="utf-8")
        if not spec.startswith("## ADDED Requirements\n"):
            errors.append("proposal-retry spec.md must start with '## ADDED Requirements'")
        requirements = re.findall(r"^### Requirement: (.+)$", spec, flags=re.MULTILINE)
        if len(requirements) != 2 or not all(
            req.startswith(prefix) for req, prefix in zip(requirements, ("PR-01", "PR-02"), strict=True)
        ):
            errors.append(f"expected PR-01..PR-02 requirement headers, got {requirements}")
        for block in re.split(r"^### Requirement: ", spec, flags=re.MULTILINE)[1:]:
            if "SHALL" not in block and "MUST" not in block:
                errors.append("proposal-retry requirement without SHALL/MUST")
            if "#### Scenario:" not in block:
                errors.append("proposal-retry requirement without Scenario")
    return errors


def main() -> int:
    errors = structural_validate()
    if errors:
        print("OpenSpec structural validation failed:")
        for error in errors:
            print(" -", error)
        return 1
    print("OpenSpec structural validation: ok")
    cli = shutil.which("openspec")
    if cli:
        env = os.environ.copy()
        env.setdefault("OPENSPEC_TELEMETRY", "0")
        for change in CHANGES:
            result = subprocess.run(
                [cli, "validate", change, "--strict"],
                cwd=str(ROOT),
                env=env,
                check=False,
            )
            if result.returncode != 0:
                return result.returncode
        print("OpenSpec CLI strict validation: ok")
    else:
        print("OpenSpec CLI not found on PATH; strict validation was not performed.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
