from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.providers import FixtureProvider
from tests.conftest import valid_response  # noqa: F401  (re-exported test helper)


class StaticProvider:
    """Provider returning a scripted ModelCallResult factory for gate tests."""

    def __init__(self, result_factory) -> None:
        self.result_factory = result_factory
        self.calls: list[dict[str, Any]] = []

    @property
    def model_name(self) -> str:
        return "static-test-model"

    def propose(self, *, inquiry_id, inquiry_text, questions, hits, corpus):
        self.calls.append(
            {
                "inquiry_id": inquiry_id,
                "inquiry_text": inquiry_text,
                "questions": questions,
                "hits": hits,
            }
        )
        return self.result_factory(inquiry_text=inquiry_text, questions=questions, hits=hits)


class SequenceProvider:
    """Return responses in order for tests that need deterministic variants."""

    def __init__(self, responses: list[dict[str, Any]]) -> None:
        self.responses = responses
        self.index = 0
        self.model_name = "sequence-test-model"

    def propose(self, *, inquiry_id, inquiry_text, questions, hits, corpus):
        from app.providers import ModelCallResult

        response = self.responses[min(self.index, len(self.responses) - 1)]
        self.index += 1
        return ModelCallResult(
            call_id=f"seq-{self.index}",
            model_name=self.model_name,
            model_digest="sequence-v1",
            prompt_version="prompt-v7",
            raw_text=json.dumps(response, ensure_ascii=False),
            parsed=response,
        )


def provider_from_file() -> FixtureProvider:
    return FixtureProvider.from_file(
        Path(__file__).resolve().parents[1] / "fixtures" / "fixture_model_responses.json"
    )
