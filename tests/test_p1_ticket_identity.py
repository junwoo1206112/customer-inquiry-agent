"""P0 counterexamples and P1 contract for sandbox ticket identity."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.providers import FixtureProvider
from app.sandbox_client import SandboxCallResult
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, make_settings
from tests.helpers import valid_response

INQUIRY = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
KEY = "identity-key-0001"
HEADERS = {"X-Reviewer-Token": REVIEWER_TOKEN}
FIELDS = (
    "ticket_id", "idempotency_key", "source_inquiry_id", "category",
    "summary", "draft", "synthetic",
)


class IdentitySandbox:
    def __init__(self, *, mode: str = "post", stage: str = "get", field: str | None = None,
                 missing: bool = False) -> None:
        self.mode, self.stage, self.field, self.missing = mode, stage, field, missing
        self.post_count = 0
        self.by_key_count = 0
        self.ticket: dict[str, Any] | None = None
        self.by_key_down = mode == "manual"

    def _response(self, stage: str) -> dict[str, Any]:
        assert self.ticket is not None
        body = self.ticket.copy()
        if stage == self.stage and self.field:
            if self.missing:
                body.pop(self.field)
            else:
                body[self.field] = {
                    "ticket_id": "TKT-WRONG",
                    "idempotency_key": "other-key",
                    "source_inquiry_id": "inq_wrong",
                    "category": "refund",
                    "summary": "other summary",
                    "draft": "other draft",
                    "synthetic": False,
                }[self.field]
        return body

    def create_ticket(self, payload: dict[str, Any], *, request_id: str | None = None):
        self.post_count += 1
        self.ticket = {**payload, "ticket_id": "TKT-IDENTITY", "synthetic": True,
                       "status": "OPEN", "created_at": "2026-12-15T00:00:00.000Z"}
        if self.mode in {"auto", "manual"}:
            return SandboxCallResult(outcome="ambiguous", attempts=1,
                                     error_code="SANDBOX_TIMEOUT", request_id=request_id or "post")
        body = self._response("post")
        return SandboxCallResult(outcome="success", status_code=201, body=body,
                                 ticket_id=body.get("ticket_id"), attempts=1,
                                 request_id=request_id or "post")

    def get_by_key(self, key: str, *, request_id: str | None = None):
        self.by_key_count += 1
        if self.by_key_down:
            return SandboxCallResult(outcome="ambiguous", status_code=503,
                                     error_code="SANDBOX_5XX", attempts=1,
                                     request_id=request_id or "by-key")
        body = self._response("by-key")
        return SandboxCallResult(outcome="success", status_code=200, body=body,
                                 ticket_id=body.get("ticket_id"), attempts=1,
                                 request_id=request_id or "by-key")

    def get_ticket(self, ticket_id: str, *, request_id: str | None = None):
        body = self._response("get")
        return SandboxCallResult(outcome="success", status_code=200, body=body,
                                 ticket_id=body.get("ticket_id"), attempts=1,
                                 request_id=request_id or "get")


def run_flow(tmp_path: Path, sandbox: IdentitySandbox):
    provider = FixtureProvider([{"match_contains": ["배송 상태"], "response": valid_response(
        "faq-shipping-001", "tracking", category="shipping", question_text=INQUIRY)}])
    app = create_app(make_settings(tmp_path, CORPUS_SRC), provider=provider)
    app.state.service.sandbox = sandbox
    client = TestClient(app)
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    inquiry_id = inquiry["id"]
    proposal = client.post(f"/inquiries/{inquiry_id}/propose").json()
    assert proposal["inquiry"]["state"] == "PROPOSED"
    review = client.post(f"/inquiries/{inquiry_id}/review", headers=HEADERS,
                         json={"decision": "APPROVE", "proposal_hash": proposal["proposal"]["hash"]})
    assert review.status_code == 200
    response = client.post(f"/inquiries/{inquiry_id}/execute",
                           headers={**HEADERS, "Idempotency-Key": KEY})
    assert response.status_code == 200
    if sandbox.mode == "manual":
        assert response.json()["execution"]["state"] == "EXECUTION_UNCERTAIN"
        sandbox.by_key_down = False
        response = client.post(f"/inquiries/{inquiry_id}/reconcile", headers=HEADERS)
    return client, inquiry_id, response


def assert_uncertain(client: TestClient, inquiry_id: str, response, sandbox: IdentitySandbox):
    assert response.status_code in {200, 409}
    data = client.get(f"/inquiries/{inquiry_id}").json()
    assert data["inquiry"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["error_code"]
    assert not any(event["event_type"] in {"TICKET_CREATED", "TICKET_RECONCILED"}
                   for event in data["events"])
    assert sandbox.post_count == 1
    blocked = client.post(f"/inquiries/{inquiry_id}/execute",
                          headers={**HEADERS, "Idempotency-Key": KEY})
    assert blocked.status_code == 409
    assert sandbox.post_count == 1


@pytest.mark.parametrize("mode", ["post", "auto", "manual"])
def test_matching_identity_succeeds(tmp_path: Path, mode: str):
    sandbox = IdentitySandbox(mode=mode)
    client, inquiry_id, response = run_flow(tmp_path, sandbox)
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTED"
    assert data["execution"]["state"] == "EXECUTED"
    assert all(data["execution"]["ticket"][field] == sandbox.ticket[field] for field in FIELDS)
    assert sandbox.post_count == 1


@pytest.mark.parametrize("field", FIELDS)
def test_post_body_mismatch_is_uncertain(tmp_path: Path, field: str):
    sandbox = IdentitySandbox(stage="post", field=field)
    client, inquiry_id, response = run_flow(tmp_path, sandbox)
    assert_uncertain(client, inquiry_id, response, sandbox)


@pytest.mark.parametrize("field", FIELDS)
@pytest.mark.parametrize("missing", [False, True], ids=["mismatch", "missing"])
def test_get_body_invalid_is_uncertain(tmp_path: Path, field: str, missing: bool):
    sandbox = IdentitySandbox(stage="get", field=field, missing=missing)
    client, inquiry_id, response = run_flow(tmp_path, sandbox)
    assert_uncertain(client, inquiry_id, response, sandbox)


@pytest.mark.parametrize("mode", ["auto", "manual"])
@pytest.mark.parametrize("stage", ["by-key", "get"])
@pytest.mark.parametrize("field", FIELDS)
def test_reconciled_identity_mismatch_is_uncertain(tmp_path: Path, mode: str, stage: str,
                                                   field: str):
    sandbox = IdentitySandbox(mode=mode, stage=stage, field=field)
    client, inquiry_id, response = run_flow(tmp_path, sandbox)
    assert_uncertain(client, inquiry_id, response, sandbox)


def test_later_live_ticket_mismatch_uses_verified_stored_ticket(tmp_path: Path):
    sandbox = IdentitySandbox()
    client, inquiry_id, _ = run_flow(tmp_path, sandbox)
    sandbox.stage = "get"
    sandbox.field = "source_inquiry_id"
    response = client.get(f"/inquiries/{inquiry_id}/ticket")
    assert response.status_code == 200
    body = response.json()
    assert body["live"] is False
    assert body["error_code"] == "TICKET_IDENTITY_MISMATCH"
    assert body["ticket"]["source_inquiry_id"] == inquiry_id
