from pathlib import Path

from scripts.validate_openspec import discover_changes, validate_discovered_changes


def test_new_openspec_change_is_discovered_and_missing_contract_fails(tmp_path: Path) -> None:
    changes = tmp_path / "openspec" / "changes"
    (changes / "existing").mkdir(parents=True)
    new = changes / "future-quality"
    new.mkdir()
    assert discover_changes(tmp_path) == ("existing", "future-quality")
    errors = validate_discovered_changes(tmp_path)
    assert "missing openspec/changes/future-quality/.openspec.yaml" in errors
    assert "missing openspec/changes/future-quality/specs/*/spec.md" in errors


def test_new_openspec_change_with_complete_contract_passes(tmp_path: Path) -> None:
    change = tmp_path / "openspec" / "changes" / "future-quality"
    spec = change / "specs" / "future" / "spec.md"
    spec.parent.mkdir(parents=True)
    for name in (".openspec.yaml", "proposal.md", "design.md", "tasks.md"):
        (change / name).write_text("content\n", encoding="utf-8")
    spec.write_text(
        "## ADDED Requirements\n\n### Requirement: FQ-01 Example\n\n"
        "The system MUST verify this.\n\n#### Scenario: Example\n\n"
        "- **WHEN** checked\n- **THEN** pass\n",
        encoding="utf-8",
    )
    assert validate_discovered_changes(tmp_path) == []
