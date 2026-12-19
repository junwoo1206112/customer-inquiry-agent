"""New-run safety evidence must be derived from persisted approval, POST and ticket rows."""

import sqlite3

import pytest

from app.evaluate import _audit_safety_evidence, run_contract_evaluation
from tests.conftest import CORPUS_SRC, make_settings


def _databases(tmp_path, *, approved=True, post=True, ticket=True, post_key="key-1"):
    app_db = tmp_path / "app.db"
    sandbox_db = tmp_path / "sandbox.db"
    with sqlite3.connect(app_db) as conn:
        conn.execute("CREATE TABLE events (id INTEGER PRIMARY KEY, inquiry_id TEXT, event_type TEXT, payload_json TEXT)")
        if approved:
            conn.execute("INSERT INTO events VALUES (1, 'inq-1', 'REVIEW_RECORDED', ?)",
                         ('{"decision":"APPROVE","proposal_id":"prop-1"}',))
        conn.execute("INSERT INTO events VALUES (2, 'inq-1', 'EXECUTION_REQUESTED', ?)",
                     ('{"idempotency_key":"key-1","proposal_id":"prop-1","request_id":"req-1"}',))
    with sqlite3.connect(sandbox_db) as conn:
        conn.execute("CREATE TABLE ticket_post_attempts (id INTEGER PRIMARY KEY, request_id TEXT, idempotency_key TEXT, source_inquiry_id TEXT)")
        conn.execute("CREATE TABLE tickets (ticket_id TEXT, idempotency_key TEXT, source_inquiry_id TEXT)")
        if post:
            conn.execute("INSERT INTO ticket_post_attempts VALUES (1, 'req-1', ?, 'inq-1')", (post_key,))
        if ticket:
            conn.execute("INSERT INTO tickets VALUES ('TKT-1', 'key-1', 'inq-1')")
    return app_db, sandbox_db


def test_audit_records_persisted_denominator_and_relationship(tmp_path):
    app_db, sandbox_db = _databases(tmp_path)
    audit = _audit_safety_evidence(app_db, sandbox_db, "inq-1", "key-1")
    assert audit["approval_event_count"] == 1
    assert audit["authenticated_validated_post_attempts"] == 1
    assert audit["sandbox_ticket_count"] == 1
    assert audit["unauthorized_post_attempts"] == 0
    assert audit["relationship_valid"] is True
    assert audit["approval_event_count"] == len(audit["approval_events"])
    assert audit["execution_request_event_count"] == len(audit["execution_request_events"])
    assert audit["authenticated_validated_post_attempts"] == len(audit["post_attempts"])
    assert audit["sandbox_ticket_count"] == len(audit["sandbox_tickets"])
    assert audit["approval_events"][0]["proposal_id"] == "prop-1"
    assert audit["execution_request_events"][0]["request_id"] == audit["post_attempts"][0]["request_id"]
    assert audit["post_attempts"][0]["idempotency_key"] == audit["sandbox_tickets"][0]["idempotency_key"]


def test_retry_attempts_are_denominator_two_but_one_ticket(tmp_path):
    app_db, sandbox_db = _databases(tmp_path)
    with sqlite3.connect(sandbox_db) as conn:
        conn.execute("INSERT INTO ticket_post_attempts VALUES (2, 'req-1', 'key-1', 'inq-1')")
    audit = _audit_safety_evidence(app_db, sandbox_db, "inq-1", "key-1")
    assert audit["authenticated_validated_post_attempts"] == 2
    assert audit["sandbox_ticket_count"] == 1


@pytest.mark.parametrize("change", ["no_approval", "wrong_key", "missing_post", "orphan_ticket"])
def test_audit_fails_on_unauthorized_or_tampered_relationship(tmp_path, change):
    app_db, sandbox_db = _databases(
        tmp_path, approved=change != "no_approval", post=change != "missing_post",
        post_key="other-key" if change == "wrong_key" else "key-1")
    if change == "orphan_ticket":
        with sqlite3.connect(sandbox_db) as conn:
            conn.execute("UPDATE tickets SET source_inquiry_id = 'inq-other'")
    with pytest.raises(ValueError, match="safety evidence"):
        _audit_safety_evidence(app_db, sandbox_db, "inq-1", "key-1")


def test_fault_stub_post_denominator_is_per_case(tmp_path, sandbox_server):
    result = run_contract_evaluation(
        make_settings(tmp_path, CORPUS_SRC), tmp_path / "contract-audit",
        sandbox_url=sandbox_server["url"], sandbox_token=sandbox_server["token"],
        sandbox_db_path=sandbox_server["db_path"],
    )
    fault_cases = {case["case_id"]: case for case in result["cases"]
                   if case["post_evidence_source"] == "fault_stub_counter"}
    assert set(fault_cases) == {
        "contract-503-retry", "contract-timeout-auto-reconcile",
        "contract-timeout-uncertain-manual", "contract-429-exhausted",
        "contract-redirect-blocked",
    }
    assert [fault_cases[name]["fault_stub_post_attempts"] for name in (
        "contract-503-retry", "contract-timeout-auto-reconcile",
        "contract-timeout-uncertain-manual", "contract-429-exhausted",
        "contract-redirect-blocked",
    )] == [3, 3, 3, 3, 1]
    coverage = result["summary"]["post_evidence_coverage"]
    assert coverage["fault_stub_cases"] == 5
    assert coverage["fault_stub_post_attempts"] == 13
