from __future__ import annotations

import asyncio
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.testclient import TestClient

from app.errors import AppError
from app.main import create_app
from app.providers import FixtureProvider
from app.safe_http import SafeHttpError, validate_loopback_url
from app.sandbox_client import SandboxCallResult, SandboxClient
from tests.conftest import (
    CORPUS_SRC,
    REVIEWER_TOKEN,
    SANDBOX_TOKEN,
    UvicornThread,
    free_port,
    make_settings,
)
from tests.helpers import valid_response

INQUIRY = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
HEADERS = {"X-Reviewer-Token": REVIEWER_TOKEN}


def shipping_provider() -> FixtureProvider:
    return FixtureProvider(
        [
            {
                "match_contains": ["배송 상태"],
                "response": valid_response(
                    "faq-shipping-001", "tracking", category="shipping", question_text=INQUIRY
                ),
            }
        ]
    )


def prepare_approved(client: TestClient) -> tuple[str, dict]:
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    proposed = client.post(f"/inquiries/{inquiry['id']}/propose").json()
    assert proposed["inquiry"]["state"] == "PROPOSED"
    approved = client.post(
        f"/inquiries/{inquiry['id']}/review",
        json={"decision": "APPROVE", "proposal_hash": proposed["proposal"]["hash"]},
        headers=HEADERS,
    )
    assert approved.status_code == 200
    assert approved.json()["inquiry"]["state"] == "APPROVED"
    return inquiry["id"], proposed


def sandbox_ticket_count(db_path: Path) -> int:
    conn = sqlite3.connect(db_path)
    try:
        return int(conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0])
    finally:
        conn.close()


def test_ci05_full_flow_uses_real_http_sandbox_and_get_verification(tmp_path: Path, sandbox_server) -> None:
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
    )
    app = create_app(settings, provider=shipping_provider())
    client = TestClient(app)
    inquiry_id, proposed = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "flow-key-0001"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTED"
    assert data["execution"]["state"] == "EXECUTED"
    assert data["execution"]["last_http_status"] == 201
    ticket_id = data["execution"]["ticket_id"]
    assert ticket_id and ticket_id.startswith("TKT-")
    assert sandbox_ticket_count(sandbox_server["db_path"]) == 1
    assert data["execution"]["ticket"]["synthetic"] is True
    assert data["execution"]["ticket"]["source_inquiry_id"] == inquiry_id
    event_types = [event["event_type"] for event in data["events"]]
    assert "EXECUTION_REQUESTED" in event_types
    assert "TICKET_CREATED" in event_types
    created_event = next(event for event in data["events"] if event["event_type"] == "TICKET_CREATED")
    assert created_event["payload"]["get_verified"] is True
    assert created_event["payload"]["http_status"] == 201

    ticket_live = client.get(f"/inquiries/{inquiry_id}/ticket")
    assert ticket_live.status_code == 200
    assert ticket_live.json()["live"] is True
    assert ticket_live.json()["ticket"]["ticket_id"] == ticket_id
    sandbox_client = httpx.Client(trust_env=False, timeout=2)
    direct = sandbox_client.get(
        f"{sandbox_server['url']}/tickets/{ticket_id}",
        headers={"X-Sandbox-Token": sandbox_server["token"]},
    )
    assert direct.status_code == 200
    assert direct.json()["category"] == "shipping"
    by_key = sandbox_client.get(
        f"{sandbox_server['url']}/tickets/by-key/flow-key-0001",
        headers={"X-Sandbox-Token": sandbox_server["token"]},
    )
    assert by_key.status_code == 200
    assert by_key.json()["ticket_id"] == ticket_id

    # Duplicate request returns same ticket without additional POST.
    duplicate = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "flow-key-0001"},
    )
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert duplicate.json()["execution"]["ticket_id"] == ticket_id
    assert sandbox_ticket_count(sandbox_server["db_path"]) == 1


def test_ci05_post_success_get_verification_failure_is_uncertain(tmp_path: Path, sandbox_server) -> None:
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
    )
    app = create_app(settings, provider=shipping_provider())
    client = TestClient(app)
    inquiry_id, _ = prepare_approved(client)
    service = app.state.service
    service.sandbox.get_ticket = lambda ticket_id, request_id=None: SandboxCallResult(
        outcome="failed",
        status_code=503,
        error_code="SANDBOX_5XX",
        request_id=request_id or "get-failed",
    )
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "get-verify-fail-1"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["error_code"] == "TICKET_GET_VERIFICATION_FAILED"
    assert any(event["event_type"] == "TICKET_GET_VERIFICATION_FAILED" for event in data["events"])

    # Different key for same proposal is rejected before any HTTP call.
    conflict = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "flow-key-0002"},
    )
    assert conflict.status_code == 409
    assert conflict.json()["detail"]["code"] == "IDEMPOTENCY_KEY_CONFLICT"
    assert sandbox_ticket_count(sandbox_server["db_path"]) == 1


def test_ci05_concurrent_duplicate_execution_creates_one_ticket(tmp_path: Path, sandbox_server) -> None:
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
    )
    app = create_app(settings, provider=shipping_provider())
    client = TestClient(app)
    inquiry_id, _ = prepare_approved(client)
    service = app.state.service

    def call_execute() -> str:
        try:
            result = service.execute(inquiry_id, "test-reviewer", "concurrent-key-1")
            return "duplicate" if result.get("duplicate") else "executed"
        except AppError as exc:
            return f"error:{exc.code}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: call_execute(), range(2)))
    assert any(result in {"executed", "duplicate"} for result in results)
    assert all(result in {"executed", "duplicate", "error:EXECUTION_IN_PROGRESS", "error:RECONCILE_REQUIRED"} for result in results)
    assert sandbox_ticket_count(sandbox_server["db_path"]) == 1
    data = client.get(f"/inquiries/{inquiry_id}").json()
    assert data["inquiry"]["state"] == "EXECUTED"
    assert [event["event_type"] for event in data["events"]].count("TICKET_CREATED") == 1


def test_sandbox_direct_auth_idempotency_validation_and_append_only(sandbox_server) -> None:
    base = sandbox_server["url"]
    token = sandbox_server["token"]
    client = httpx.Client(trust_env=False, timeout=2)
    assert client.post(f"{base}/tickets", json={}).status_code == 401
    payload = {
        "idempotency_key": "direct-key-1",
        "category": "shipping",
        "summary": "요약",
        "draft": "합성 초안",
        "source_inquiry_id": "inq_test",
    }
    assert client.post(f"{base}/tickets", json=payload).status_code == 401
    assert client.post(
        f"{base}/tickets", json={**payload, "extra": "blocked"}, headers={"X-Sandbox-Token": token}
    ).status_code == 422
    created = client.post(f"{base}/tickets", json=payload, headers={"X-Sandbox-Token": token})
    assert created.status_code == 201
    assert created.json()["duplicate"] is False
    ticket_id = created.json()["ticket_id"]
    duplicate = client.post(f"{base}/tickets", json=payload, headers={"X-Sandbox-Token": token})
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert duplicate.json()["ticket_id"] == ticket_id
    assert sandbox_ticket_count(sandbox_server["db_path"]) == 1
    assert client.get(f"{base}/tickets/missing-id", headers={"X-Sandbox-Token": token}).status_code == 404
    assert client.get(f"{base}/tickets/by-key/missing", headers={"X-Sandbox-Token": token}).status_code == 404
    conn = sqlite3.connect(sandbox_server["db_path"])
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE tickets SET summary = 'tamper' WHERE ticket_id = ?", (ticket_id,))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM tickets WHERE ticket_id = ?", (ticket_id,))
    conn.close()


class FaultState:
    def __init__(self) -> None:
        self.mode = "healthy"
        self.by_key_down = False
        self.post_count = 0
        self.by_key_count = 0
        self.tickets: dict[str, dict[str, Any]] = {}
        self.keys: dict[str, str] = {}

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        key = payload["idempotency_key"]
        if key in self.keys:
            return self.tickets[self.keys[key]]
        ticket = {
            "ticket_id": f"TKT-FAULT-{len(self.tickets) + 1}",
            "idempotency_key": key,
            "category": payload["category"],
            "summary": payload["summary"],
            "draft": payload["draft"],
            "source_inquiry_id": payload["source_inquiry_id"],
            "status": "OPEN",
            "synthetic": True,
            "created_at": "2026-12-15T00:00:00.000Z",
        }
        self.tickets[ticket["ticket_id"]] = ticket
        self.keys[key] = ticket["ticket_id"]
        return ticket


def build_fault_app(state: FaultState) -> FastAPI:
    app = FastAPI()

    @app.get("/health")
    def health():
        return {"status": "ok"}

    @app.post("/tickets")
    async def create_ticket(request: Request):
        payload = await request.json()
        state.post_count += 1
        mode = state.mode
        if mode == "redirect":
            return RedirectResponse(url="http://example.com/evil", status_code=307)
        if mode == "always_503":
            return JSONResponse(status_code=503, content={"detail": "unavailable"})
        if mode == "always_429":
            return JSONResponse(status_code=429, content={"detail": "rate limited"})
        if mode == "503_then_success" and state.post_count <= 2:
            return JSONResponse(status_code=503, content={"detail": "temporary"})
        if mode == "timeout_create":
            ticket = state.create(payload)
            await asyncio.sleep(0.5)
            return JSONResponse(status_code=201, content={**ticket, "duplicate": False})
        if mode == "timeout_empty":
            await asyncio.sleep(0.5)
            return JSONResponse(status_code=201, content={"ticket_id": "TKT-LATE"})
        existed = payload["idempotency_key"] in state.keys
        ticket = state.create(payload)
        duplicate = existed
        status = 200 if duplicate else 201
        return JSONResponse(status_code=status, content={**ticket, "duplicate": duplicate})

    @app.get("/tickets/by-key/{key}")
    def by_key(key: str):
        state.by_key_count += 1
        if state.by_key_down:
            return JSONResponse(status_code=503, content={"detail": "down"})
        ticket_id = state.keys.get(key)
        if not ticket_id:
            return JSONResponse(status_code=404, content={"detail": "not found"})
        return JSONResponse(status_code=200, content=state.tickets[ticket_id])

    @app.get("/tickets/{ticket_id}")
    def get_ticket(ticket_id: str):
        ticket = state.tickets.get(ticket_id)
        if not ticket:
            return JSONResponse(status_code=404, content={"detail": "not found"})
        return JSONResponse(status_code=200, content=ticket)

    return app


@pytest.fixture
def fault_server():
    state = FaultState()
    port = free_port()
    server = UvicornThread(build_fault_app(state), port)
    server.start()
    try:
        yield {"url": server.url, "state": state}
    finally:
        server.stop()


def build_fault_gateway(tmp_path: Path, fault_server, *, timeout: float = 0.15):
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=fault_server["url"],
        sandbox_token=SANDBOX_TOKEN,
        sandbox_timeout_seconds=timeout,
        sandbox_max_retries=2,
        sandbox_retry_backoff_seconds=0.0,
    )
    app = create_app(settings, provider=shipping_provider())
    return app, TestClient(app)


def test_ci05_retry_503_then_success(tmp_path: Path, fault_server) -> None:
    fault_server["state"].mode = "503_then_success"
    _, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-503-key"},
    )
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTED"
    assert data["execution"]["attempts"] == 3
    assert fault_server["state"].post_count == 3
    assert len(fault_server["state"].tickets) == 1


def test_ci05_timeout_then_auto_reconcile_finds_created_ticket(tmp_path: Path, fault_server) -> None:
    fault_server["state"].mode = "timeout_create"
    _, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-timeout-key"},
    )
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTED"
    assert data["execution"]["state"] == "EXECUTED"
    assert data["execution"]["attempts"] == 3
    assert data["execution"]["ticket_id"] == "TKT-FAULT-1"
    assert len(fault_server["state"].tickets) == 1
    assert any(event["event_type"] == "TICKET_RECONCILED" for event in data["events"])


def test_ci05_auto_reconcile_requires_ticket_get(tmp_path: Path, fault_server) -> None:
    fault_server["state"].mode = "timeout_create"
    app, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    app.state.service.sandbox.get_ticket = lambda ticket_id, request_id=None: SandboxCallResult(
        outcome="failed", status_code=404, error_code="SANDBOX_404", request_id=request_id or "get-failed"
    )
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "auto-get-fail-key"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["error_code"] == "TICKET_GET_VERIFICATION_FAILED"
    assert len(fault_server["state"].tickets) == 1


def test_ci05_timeout_uncertain_then_manual_reconcile(tmp_path: Path, fault_server) -> None:
    state = fault_server["state"]
    state.mode = "timeout_create"
    state.by_key_down = True
    _, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-uncertain-key"},
    )
    data = response.json()
    assert data["inquiry"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["state"] == "EXECUTION_UNCERTAIN"
    assert len(state.tickets) == 1
    # Reconcile while sandbox lookup is still down: 409 and state remains uncertain.
    failed = client.post(f"/inquiries/{inquiry_id}/reconcile", headers=HEADERS)
    assert failed.status_code == 409
    assert failed.json()["detail"]["code"] == "RECONCILE_FAILED"
    assert client.get(f"/inquiries/{inquiry_id}").json()["inquiry"]["state"] == "EXECUTION_UNCERTAIN"
    # Execute while uncertain is blocked.
    blocked = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-uncertain-key"},
    )
    assert blocked.status_code == 409
    assert blocked.json()["detail"]["code"] == "RECONCILE_REQUIRED"
    # Sandbox recovers; reconcile finds the existing ticket.
    state.by_key_down = False
    state.mode = "healthy"
    reconciled = client.post(f"/inquiries/{inquiry_id}/reconcile", headers=HEADERS)
    assert reconciled.status_code == 200
    result = reconciled.json()
    assert result["inquiry"]["state"] == "EXECUTED"
    assert result["execution"]["ticket_id"] == "TKT-FAULT-1"
    assert len(state.tickets) == 1
    assert any(event["event_type"] == "TICKET_RECONCILED" for event in result["events"])


def test_ci05_manual_reconcile_requires_ticket_get(tmp_path: Path, fault_server) -> None:
    state = fault_server["state"]
    state.mode = "timeout_create"
    state.by_key_down = True
    app, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "manual-get-fail-key"},
    )
    assert response.json()["inquiry"]["state"] == "EXECUTION_UNCERTAIN"
    state.by_key_down = False
    app.state.service.sandbox.get_ticket = lambda ticket_id, request_id=None: SandboxCallResult(
        outcome="failed", status_code=404, error_code="SANDBOX_404", request_id=request_id or "get-failed"
    )
    failed = client.post(f"/inquiries/{inquiry_id}/reconcile", headers=HEADERS)
    assert failed.status_code == 409
    assert failed.json()["detail"]["code"] == "RECONCILE_FAILED"
    data = client.get(f"/inquiries/{inquiry_id}").json()
    assert data["execution"]["state"] == "EXECUTION_UNCERTAIN"
    assert data["execution"]["error_code"] == "TICKET_GET_VERIFICATION_FAILED"
    assert len(state.tickets) == 1


def test_ci05_timeout_not_created_allows_same_key_retry_only(tmp_path: Path, fault_server) -> None:
    state = fault_server["state"]
    state.mode = "timeout_empty"
    _, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-empty-key"},
    )
    data = response.json()
    assert data["inquiry"]["state"] == "APPROVED"
    assert data["execution"]["state"] == "FAILED"
    assert data["execution"]["error_code"] == "RECONCILED_NOT_FOUND"
    assert len(state.tickets) == 0
    other_key = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "different-key"},
    )
    assert other_key.status_code == 409
    assert other_key.json()["detail"]["code"] == "IDEMPOTENCY_KEY_CONFLICT"
    state.mode = "healthy"
    retried = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-empty-key"},
    )
    assert retried.status_code == 200
    retried_data = retried.json()
    assert retried_data["inquiry"]["state"] == "EXECUTED"
    assert len(state.tickets) == 1
    assert any(event["event_type"] == "EXECUTION_RETRY_REQUESTED" for event in retried_data["events"])


def test_ci05_429_exhausted_marks_failed_without_ticket(tmp_path: Path, fault_server) -> None:
    fault_server["state"].mode = "always_429"
    _, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-429-key"},
    )
    data = response.json()
    assert data["inquiry"]["state"] == "FAILED"
    assert data["execution"]["state"] == "FAILED"
    assert data["execution"]["error_code"] == "SANDBOX_429"
    assert data["execution"]["attempts"] == 3
    assert len(fault_server["state"].tickets) == 0
    # FAILED cannot be retried with a different key or without reconciliation.
    retry = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-429-key"},
    )
    assert retry.status_code == 409


def test_ci05_redirect_is_blocked_not_followed(tmp_path: Path, fault_server) -> None:
    state = fault_server["state"]
    state.mode = "redirect"
    _, client = build_fault_gateway(tmp_path, fault_server)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "fault-redirect-key"},
    )
    data = response.json()
    assert data["inquiry"]["state"] == "FAILED"
    assert data["execution"]["error_code"] == "REDIRECT_BLOCKED"
    assert state.post_count == 1
    assert len(state.tickets) == 0


def test_ci05_unsafe_target_blocked_before_network(monkeypatch, tmp_path: Path) -> None:
    settings = make_settings(tmp_path, CORPUS_SRC, sandbox_url="http://example.com:8090")
    client = SandboxClient(settings)

    def fail_httpx(*args, **kwargs):
        raise AssertionError("network must not be attempted for unsafe URL")

    monkeypatch.setattr(httpx, "Client", fail_httpx)
    result = client.create_ticket(
        {
            "idempotency_key": "unsafe-key-1",
            "category": "shipping",
            "summary": "x",
            "draft": "y",
            "source_inquiry_id": "inq",
        }
    )
    assert result.outcome == "failed"
    assert result.error_code == "UNSAFE_HOST"
    assert result.http_statuses == []
    with pytest.raises(SafeHttpError):
        validate_loopback_url("http://localhost:8090")
    with pytest.raises(SafeHttpError):
        validate_loopback_url("http://127.0.0.1:9999", expected_port=8090)
    with pytest.raises(SafeHttpError):
        validate_loopback_url("https://127.0.0.1:8090")


def test_ci05_proxy_environment_is_ignored(tmp_path: Path, sandbox_server, monkeypatch) -> None:
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("ALL_PROXY", "http://127.0.0.1:1")
    monkeypatch.setenv("NO_PROXY", "")
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
    )
    app = create_app(settings, provider=shipping_provider())
    client = TestClient(app)
    inquiry_id, _ = prepare_approved(client)
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "proxy-ignored-key"},
    )
    assert response.status_code == 200
    assert response.json()["inquiry"]["state"] == "EXECUTED"
    assert sandbox_ticket_count(sandbox_server["db_path"]) == 1
