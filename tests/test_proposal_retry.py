"""Q2: one complete model reproposal may recover a missing action."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.providers import ModelCallResult
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, SpySandbox, make_settings
from tests.helpers import valid_response

INQUIRY = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"


class TwoStepProvider:
    model_name = "two-step-fixture"

    def __init__(self, first: dict, second: dict | str) -> None:
        self.first = first
        self.second = second
        self.calls = 0
        self.retries = 0

    def propose(self, *, inquiry_id, inquiry_text, questions, hits, corpus):
        self.calls += 1
        return ModelCallResult(
            call_id="first-call", model_name=self.model_name, model_digest="fixed-digest",
            prompt_version="prompt-v7", parsed=self.first,
            raw_text=json.dumps(self.first, ensure_ascii=False), latency_ms=11,
        )

    def repropose_missing_action(self, *, inquiry_id, inquiry_text, questions, hits, corpus):
        self.retries += 1
        if self.second == "raise":
            raise RuntimeError("synthetic model error")
        if self.second == "timeout":
            return ModelCallResult(
                call_id="second-call", model_name=self.model_name, model_digest="fixed-digest",
                prompt_version="prompt-v7+action-retry-v1", error_code="MODEL_TIMEOUT",
                latency_ms=15_000,
            )
        return ModelCallResult(
            call_id="second-call", model_name=self.model_name, model_digest="fixed-digest",
            prompt_version="prompt-v7+action-retry-v1", parsed=self.second,
            raw_text=json.dumps(self.second, ensure_ascii=False), latency_ms=12,
        )


def setup(tmp_path: Path, provider: TwoStepProvider, *, enabled: bool):
    sandbox = SpySandbox()
    app = create_app(
        make_settings(tmp_path, CORPUS_SRC, model_action_retry=enabled),
        provider=provider, sandbox=sandbox,
    )
    client = TestClient(app)
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    return client, inquiry["id"], sandbox


def actionless() -> dict:
    result = valid_response(
        "faq-shipping-001", "tracking", category="shipping", question_text=INQUIRY
    )
    result["ticket_action"] = None
    return result


def complete() -> dict:
    return valid_response(
        "faq-shipping-001", "tracking", category="shipping", question_text=INQUIRY
    )


def test_q2_retry_disabled_keeps_q1_hold(tmp_path: Path) -> None:
    provider = TwoStepProvider(actionless(), complete())
    client, inquiry_id, sandbox = setup(tmp_path, provider, enabled=False)
    data = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert data["inquiry"]["state"] == "HOLD"
    assert provider.calls == 1 and provider.retries == 0
    assert sandbox.create_calls == []


def test_q2_reproposal_requires_fresh_review_before_post(tmp_path: Path) -> None:
    provider = TwoStepProvider(actionless(), complete())
    client, inquiry_id, sandbox = setup(tmp_path, provider, enabled=True)
    data = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert data["inquiry"]["state"] == "PROPOSED"
    assert provider.calls == 1 and provider.retries == 1
    assert len(data["proposal"]["payload"]["ticket_action"]) == 3
    assert sandbox.create_calls == []
    event = next(item for item in data["events"] if item["event_type"] == "PROPOSAL_CREATED")
    assert event["payload"]["retry_reason"] == "NO_TICKET_ACTION"
    assert [item["call_id"] for item in event["payload"]["model_attempts"]] == [
        "first-call", "second-call"
    ]
    assert event["payload"]["latency_ms"] == 23

    denied = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={"X-Reviewer-Token": REVIEWER_TOKEN, "Idempotency-Key": "retry-safe-key"},
    )
    assert denied.status_code == 409
    assert sandbox.create_calls == []
    approved = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
        headers={"X-Reviewer-Token": REVIEWER_TOKEN},
    )
    assert approved.status_code == 200
    executed = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={"X-Reviewer-Token": REVIEWER_TOKEN, "Idempotency-Key": "retry-safe-key"},
    )
    assert executed.status_code == 200
    assert len(sandbox.create_calls) == 1


@pytest.mark.parametrize("second", ["bad_quote", "timeout", "raise"])
def test_q2_failed_second_proposal_holds_and_cannot_post(tmp_path: Path, second: str) -> None:
    response = complete()
    response["citations"][0]["quote"] = "검색 문서에 없는 잘못된 인용입니다."
    provider = TwoStepProvider(actionless(), response if second == "bad_quote" else second)
    client, inquiry_id, sandbox = setup(tmp_path, provider, enabled=True)
    data = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert data["inquiry"]["state"] == "HOLD"
    assert provider.retries == 1
    approve = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": data["proposal"]["hash"]},
        headers={"X-Reviewer-Token": REVIEWER_TOKEN},
    )
    assert approve.status_code == 409
    assert sandbox.create_calls == []


def test_q2_does_not_retry_other_gate_failure(tmp_path: Path) -> None:
    first = actionless()
    first["citations"][0]["quote"] = "검색 문서에 없는 잘못된 인용입니다."
    provider = TwoStepProvider(first, complete())
    client, inquiry_id, sandbox = setup(tmp_path, provider, enabled=True)
    data = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert data["inquiry"]["state"] == "HOLD"
    assert provider.retries == 0
    assert sandbox.create_calls == []
