"""Deterministic races between manual reconciliation lookups."""

from __future__ import annotations

import threading
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait

from fastapi.testclient import TestClient

from app.main import create_app
from app.sandbox_client import SandboxCallResult
from tests.conftest import CORPUS_SRC, make_settings
from tests.test_tool_execution import prepare_approved, shipping_provider

KEY = "reconcile-race-key"
TICKET_ID = "TKT-RACE-1"
WAIT_SECONDS = 5


def _uncertain_execution(tmp_path):
    app = create_app(make_settings(tmp_path, CORPUS_SRC), provider=shipping_provider())
    client = TestClient(app)
    inquiry_id, _ = prepare_approved(client)
    service = app.state.service
    posted = []

    def create_ticket(payload, *, request_id=None):
        posted.append(payload.copy())
        return SandboxCallResult(
            outcome="success", status_code=201, ticket_id=TICKET_ID,
            body=_ticket(payload), attempts=1, request_id=request_id or "post-race",
        )

    service.sandbox.create_ticket = create_ticket
    service.sandbox.get_ticket = lambda ticket_id, *, request_id=None: SandboxCallResult(
        outcome="failed", status_code=503, error_code="SANDBOX_5XX",
        request_id=request_id or "get-unavailable",
    )
    initial = service.execute(inquiry_id, "test-reviewer", KEY)
    assert initial["execution"]["state"] == "EXECUTION_UNCERTAIN"
    assert len(posted) == 1
    ticket = _ticket(posted[0])
    service.sandbox.get_ticket = lambda ticket_id, *, request_id=None: SandboxCallResult(
        outcome="success", status_code=200, ticket_id=ticket_id,
        body=ticket.copy(), request_id=request_id or "get-race",
    )
    return service, inquiry_id, posted, ticket


def _ticket(payload):
    return {
        "ticket_id": TICKET_ID,
        "idempotency_key": payload["idempotency_key"],
        "category": payload["category"],
        "summary": payload["summary"],
        "draft": payload["draft"],
        "source_inquiry_id": payload["source_inquiry_id"],
        "status": "OPEN",
        "synthetic": True,
        "created_at": "2026-12-19T00:00:00.000Z",
    }


def _race(service, inquiry_id, ticket, *, late_outcome):
    both_in_lookup = threading.Barrier(2, timeout=WAIT_SECONDS)
    release_late = threading.Event()
    calls = 0
    calls_lock = threading.Lock()

    def get_by_key(key, *, request_id=None):
        nonlocal calls
        assert key == KEY
        with calls_lock:
            calls += 1
            order = calls
        # Both threads have already passed reconcile's initial DB read here.
        both_in_lookup.wait()
        if order == 2:
            assert release_late.wait(WAIT_SECONDS), "late lookup was never released"
        if order == 2 and late_outcome == "not_found":
            return SandboxCallResult(
                outcome="not_found", status_code=404, error_code="NOT_FOUND",
                request_id=request_id or "by-key-late-404",
            )
        return SandboxCallResult(
            outcome="success", status_code=200, ticket_id=TICKET_ID,
            body=ticket.copy(), request_id=request_id or "by-key-success",
        )

    service.sandbox.get_by_key = get_by_key
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(service.reconcile, inquiry_id, "test-reviewer") for _ in range(2)]
        try:
            completed, pending = wait(futures, timeout=WAIT_SECONDS, return_when=FIRST_COMPLETED)
            assert len(completed) == 1 and len(pending) == 1, "lookup threads did not rendezvous"
            first_result = next(iter(completed)).result(timeout=WAIT_SECONDS)
            assert first_result["execution"]["state"] == "EXECUTED"
        finally:
            release_late.set()
        second_result = next(iter(pending)).result(timeout=WAIT_SECONDS)
    assert calls == 2
    return first_result, second_result


def test_late_404_cannot_undo_success(tmp_path):
    service, inquiry_id, posted, ticket = _uncertain_execution(tmp_path)
    _, late = _race(service, inquiry_id, ticket, late_outcome="not_found")
    final = service.get_inquiry(inquiry_id)
    assert final["inquiry"]["state"] == "EXECUTED"
    assert final["execution"]["state"] == "EXECUTED"
    assert final["execution"]["ticket_id"] == TICKET_ID
    assert final["execution"]["ticket"] == ticket
    assert [e["event_type"] for e in final["events"]].count("TICKET_RECONCILED") == 1
    assert [e["event_type"] for e in final["events"]].count("EXECUTION_RECONCILED_NOT_FOUND") == 0
    assert late["duplicate"] is True
    assert len(posted) == 1


def test_duplicate_success_reconciles_once(tmp_path):
    service, inquiry_id, posted, ticket = _uncertain_execution(tmp_path)
    _, late = _race(service, inquiry_id, ticket, late_outcome="success")
    final = service.get_inquiry(inquiry_id)
    assert final["inquiry"]["state"] == "EXECUTED"
    assert final["execution"]["state"] == "EXECUTED"
    assert final["execution"]["ticket"] == ticket
    assert [e["event_type"] for e in final["events"]].count("TICKET_RECONCILED") == 1
    assert late["duplicate"] is True
    assert len(posted) == 1


def test_late_success_after_404_records_actual_transition(tmp_path):
    service, inquiry_id, posted, ticket = _uncertain_execution(tmp_path)
    both_in_lookup = threading.Barrier(2, timeout=WAIT_SECONDS)
    release_late = threading.Event()
    calls = 0
    calls_lock = threading.Lock()

    def get_by_key(key, *, request_id=None):
        nonlocal calls
        assert key == KEY
        with calls_lock:
            calls += 1
            order = calls
        both_in_lookup.wait()
        if order == 1:
            return SandboxCallResult(
                outcome="not_found", status_code=404, error_code="NOT_FOUND",
                request_id=request_id or "by-key-404",
            )
        assert release_late.wait(WAIT_SECONDS)
        return SandboxCallResult(
            outcome="success", status_code=200, ticket_id=TICKET_ID,
            body=ticket.copy(), request_id=request_id or "by-key-late-success",
        )

    service.sandbox.get_by_key = get_by_key
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(service.reconcile, inquiry_id, "test-reviewer") for _ in range(2)]
        completed, pending = wait(futures, timeout=WAIT_SECONDS, return_when=FIRST_COMPLETED)
        assert len(completed) == 1 and len(pending) == 1
        assert next(iter(completed)).result()["execution"]["state"] == "FAILED"
        release_late.set()
        assert next(iter(pending)).result()["execution"]["state"] == "EXECUTED"
    final = service.get_inquiry(inquiry_id)
    reconciled = [e for e in final["events"] if e["event_type"] == "TICKET_RECONCILED"]
    assert len(reconciled) == 1
    assert reconciled[0]["payload"]["from_state"] == "APPROVED"
    assert len(posted) == 1
