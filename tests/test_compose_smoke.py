"""Exercise the R1 smoke contract against a native fixture gateway."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from app.providers import FixtureProvider
from scripts.check_compose_runtime import after, before
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, make_settings


def test_smoke_before_and_after_service_restart(tmp_path: Path, sandbox_server) -> None:
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
    )
    fixture_path = Path(__file__).resolve().parents[1] / "fixtures" / "fixture_model_responses.json"
    first = create_app(settings, provider=FixtureProvider.from_file(fixture_path))
    state_path = tmp_path / "r1-smoke.json"
    before(TestClient(first), REVIEWER_TOKEN, state_path)
    state = json.loads(state_path.read_text(encoding="utf-8"))
    assert "token" not in state

    restarted = create_app(settings, provider=FixtureProvider.from_file(fixture_path))
    after(TestClient(restarted), REVIEWER_TOKEN, state_path)
