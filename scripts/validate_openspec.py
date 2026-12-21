"""Validate OpenSpec artifacts structurally, and delegate to the real CLI when available."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANGE_DIR = ROOT / "openspec" / "changes" / "build-customer-inquiry-agent"
QUALITY_CHANGE_DIR = ROOT / "openspec" / "changes" / "hold-missing-ticket-action"
RETRY_CHANGE_DIR = ROOT / "openspec" / "changes" / "retry-missing-action-proposal"


def discover_changes(root: Path = ROOT) -> tuple[str, ...]:
    changes_dir = root / "openspec" / "changes"
    if not changes_dir.is_dir():
        return ()
    return tuple(sorted(path.name for path in changes_dir.iterdir() if path.is_dir()))


def validate_discovered_changes(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    changes = discover_changes(root)
    if not changes:
        return ["no OpenSpec changes found"]
    for change in changes:
        change_dir = root / "openspec" / "changes" / change
        for name in (".openspec.yaml", "proposal.md", "design.md", "tasks.md"):
            if not (change_dir / name).is_file():
                errors.append(f"missing openspec/changes/{change}/{name}")
        specs = sorted((change_dir / "specs").glob("*/spec.md"))
        if not specs:
            errors.append(f"missing openspec/changes/{change}/specs/*/spec.md")
        for path in specs:
            spec = path.read_text(encoding="utf-8")
            requirements = re.split(r"^### Requirement: ", spec, flags=re.MULTILINE)[1:]
            if not (spec.startswith("## ADDED Requirements\n") or spec.startswith("## MODIFIED Requirements\n")):
                errors.append(f"invalid requirement section: {path.relative_to(root)}")
            if not requirements:
                errors.append(f"no requirements: {path.relative_to(root)}")
            for block in requirements:
                if ("SHALL" not in block and "MUST" not in block) or "#### Scenario:" not in block:
                    errors.append(f"incomplete requirement: {path.relative_to(root)}")
    return errors


def structural_validate() -> list[str]:
    errors: list[str] = validate_discovered_changes()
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
        expected = [f"CI-0{index}" for index in range(1, 8)]
        if len(requirements) != len(expected) or not all(
            req.startswith(prefix) for req, prefix in zip(requirements, expected, strict=True)
        ):
            errors.append(f"expected CI-01..CI-07 requirement headers, got {requirements}")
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
        for change in discover_changes():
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
