"""The sandbox records actual authenticated HTTP POST attempts separately from tickets."""

import sqlite3

import pytest
from fastapi.testclient import TestClient

from sandbox_app.main import SandboxSettings, create_app


def test_ticket_post_attempts_include_idempotent_duplicate(tmp_path):
    db_path = tmp_path / "sandbox.db"
    client = TestClient(create_app(SandboxSettings(db_path=db_path, token="audit-token")))
    body = {
        "idempotency_key": "audit-key-0001",
        "source_inquiry_id": "inq-audit",
        "category": "shipping",
        "summary": "합성 배송 문의",
        "draft": "배송 상태를 확인합니다.",
    }
    headers = {"X-Sandbox-Token": "audit-token", "X-Request-Id": "audit-request"}
    assert client.post("/tickets", json=body, headers=headers).status_code == 201
    assert client.post("/tickets", json=body, headers=headers).status_code == 200
    assert client.post("/tickets", json=body).status_code == 401
    with sqlite3.connect(db_path) as conn:
        attempts = conn.execute(
            "SELECT request_id, idempotency_key, source_inquiry_id FROM ticket_post_attempts ORDER BY id"
        ).fetchall()
        tickets = conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    assert attempts == [("audit-request", "audit-key-0001", "inq-audit")] * 2
    assert tickets == 1
    with sqlite3.connect(db_path) as conn:
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute("DELETE FROM ticket_post_attempts WHERE id = 1")
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            conn.execute("UPDATE ticket_post_attempts SET request_id = 'changed' WHERE id = 1")
