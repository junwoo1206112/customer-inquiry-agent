"""Restricted local mode closes anonymous reads and direct sandbox writes."""

from __future__ import annotations

import json
import re
import sqlite3
import time
from pathlib import Path

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.gateway_proof import sign_gateway_request, verify_gateway_request
from app.main import create_app
from sandbox_app.main import SandboxSettings
from sandbox_app.main import create_app as create_sandbox_app
from tests.conftest import CORPUS_SRC, UvicornThread, free_port, make_settings
from tests.helpers import provider_from_file

INQUIRY = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
REVIEWER = "restricted-reviewer-token-unique-123"
SANDBOX = "restricted-sandbox-token-unique-456"
SESSION = "restricted-session-secret-unique-789"
PROOF = "restricted-proof-key-unique-abc"


def restricted_settings(tmp_path: Path, url: str) -> Settings:
    return make_settings(tmp_path, CORPUS_SRC, sandbox_url=url, sandbox_token=SANDBOX,
                         reviewer_token=REVIEWER, session_secret=SESSION,
                         local_trust_mode="restricted", gateway_proof_key=PROOF)


def test_restricted_mode_rejects_demo_or_reused_secrets(tmp_path):
    with pytest.raises(ValueError, match="distinct"):
        create_app(make_settings(tmp_path, CORPUS_SRC, local_trust_mode="restricted"), provider=provider_from_file())
    with pytest.raises(ValueError, match="distinct"):
        create_app(make_settings(tmp_path, CORPUS_SRC, local_trust_mode="restricted",
                                 reviewer_token=REVIEWER, sandbox_token=SANDBOX,
                                 session_secret=SESSION, gateway_proof_key=SANDBOX), provider=provider_from_file())
    with pytest.raises(ValueError, match="distinct"):
        create_sandbox_app(SandboxSettings(db_path=tmp_path / "sandbox.db", token=SANDBOX,
                                           local_trust_mode="restricted", gateway_proof_key=SANDBOX))


def test_restricted_environment_requires_explicit_session_secret(monkeypatch):
    monkeypatch.setenv("LOCAL_TRUST_MODE", "restricted")
    monkeypatch.delenv("SESSION_SECRET", raising=False)
    with pytest.raises(ValueError, match="SESSION_SECRET"):
        Settings.from_env()


def test_gateway_proof_binds_exact_body_request_and_time():
    body = b'{"idempotency_key":"key-1"}'
    signature = sign_gateway_request(PROOF, "100", "req-1", body)
    assert verify_gateway_request(PROOF, "100", "req-1", body, signature, now=100)
    assert not verify_gateway_request(PROOF, "100", "req-2", body, signature, now=100)
    assert not verify_gateway_request(PROOF, "100", "req-1", body + b" ", signature, now=100)
    assert not verify_gateway_request(PROOF, "100", "req-1", body, signature, now=161)
    assert not verify_gateway_request(PROOF, "bad", "req-1", body, signature, now=100)


def test_restricted_http_boundary_and_approved_gateway_write(tmp_path):
    port = free_port()
    db_path = tmp_path / "sandbox.db"
    sandbox_app = create_sandbox_app(SandboxSettings(db_path=db_path, token=SANDBOX,
                                                     local_trust_mode="restricted", gateway_proof_key=PROOF))
    server = UvicornThread(sandbox_app, port)
    server.start()
    try:
        settings = restricted_settings(tmp_path, server.url)
        client = TestClient(create_app(settings, provider=provider_from_file()))
        body = {"text": INQUIRY, "synthetic": True}
        assert client.get("/health").json() == {"status": "ok", "synthetic_only": True}
        for path in ("/inquiries", "/inquiries/unknown", "/inquiries/unknown/events", "/inquiries/unknown/ticket"):
            assert client.get(path).status_code == 401
            assert client.get(path, headers={"X-Reviewer-Token": "wrong"}).status_code == 401
        assert client.post("/inquiries", json=body).status_code == 401
        assert client.post("/inquiries/unknown/propose").status_code == 401
        assert client.get("/", follow_redirects=False).status_code == 303
        assert client.get("/ui/inquiries/unknown", follow_redirects=False).status_code == 303
        assert client.post("/ui/inquiries", data={"text": INQUIRY}, follow_redirects=False).status_code == 303

        direct_payload = {"idempotency_key": "direct-1", "category": "shipping", "summary": "합성 요약",
                          "draft": "합성 초안", "source_inquiry_id": "inq-direct"}
        with httpx.Client(trust_env=False) as sandbox_client:
            direct = sandbox_client.post(server.url + "/tickets", json=direct_payload,
                                         headers={"X-Sandbox-Token": SANDBOX})
            assert direct.status_code == 401
            raw = json.dumps(direct_payload, ensure_ascii=False, separators=(",", ":")).encode()
            signed = sign_gateway_request(PROOF, "100", "req-direct", raw)
            expired = sandbox_client.post(server.url + "/tickets", content=raw, headers={
                "X-Sandbox-Token": SANDBOX, "Content-Type": "application/json", "X-Request-Id": "req-direct",
                "X-Gateway-Timestamp": "100", "X-Gateway-Proof": signed,
            })
            assert expired.status_code == 401
            timestamp = str(int(time.time()))
            tampered = sandbox_client.post(server.url + "/tickets", content=raw + b" ", headers={
                "X-Sandbox-Token": SANDBOX, "Content-Type": "application/json", "X-Request-Id": "req-direct",
                "X-Gateway-Timestamp": timestamp,
                "X-Gateway-Proof": sign_gateway_request(PROOF, timestamp, "req-direct", raw),
            })
            assert tampered.status_code == 401
        with sqlite3.connect(db_path) as conn:
            assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 0
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 0

        headers = {"X-Reviewer-Token": REVIEWER}
        assert client.post("/inquiries", json={"text": INQUIRY, "synthetic": False}, headers=headers).status_code == 422
        assert client.post("/inquiries", json={"text": "email test@example.com", "synthetic": True},
                           headers=headers).status_code == 422
        inquiry = client.post("/inquiries", json=body, headers=headers)
        assert inquiry.status_code == 201
        inquiry_id = inquiry.json()["id"]
        assert client.get(f"/inquiries/{inquiry_id}").status_code == 401
        assert client.get(f"/inquiries/{inquiry_id}", headers=headers).status_code == 200
        proposed = client.post(f"/inquiries/{inquiry_id}/propose", headers=headers)
        assert proposed.status_code == 200
        proposal = proposed.json()["proposal"]
        assert proposal["gate_status"] == "PASS"
        review = client.post(f"/inquiries/{inquiry_id}/review", headers=headers,
                             json={"decision": "APPROVE", "proposal_hash": proposal["hash"]})
        assert review.status_code == 200
        executed = client.post(f"/inquiries/{inquiry_id}/execute", headers={**headers, "Idempotency-Key": "s1-key-1"})
        assert executed.status_code == 200
        assert client.get(f"/inquiries/{inquiry_id}/ticket", headers=headers).status_code == 200
        duplicate = client.post(f"/inquiries/{inquiry_id}/execute", headers={**headers, "Idempotency-Key": "s1-key-1"})
        assert duplicate.status_code == 200
        with sqlite3.connect(db_path) as conn:
            assert conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0] == 1
            assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 1

        conflict = client.post("/inquiries", json={"text": "행사 상품인데 미개봉 상태입니다. 환불이 가능한가요?",
                                                   "synthetic": True}, headers=headers).json()
        held = client.post(f"/inquiries/{conflict['id']}/propose", headers=headers).json()
        assert held["inquiry"]["state"] == "HOLD"
        blocked = client.post(f"/inquiries/{conflict['id']}/review", headers=headers,
                              json={"decision": "APPROVE", "proposal_hash": held["proposal"]["hash"]})
        assert blocked.status_code == 409
        with sqlite3.connect(db_path) as conn:
            assert conn.execute("SELECT COUNT(*) FROM ticket_post_attempts").fetchone()[0] == 1

        login = client.post("/ui/login", data={"token": REVIEWER}, follow_redirects=False)
        assert login.status_code == 303
        index = client.get("/")
        assert index.status_code == 200
        token_match = re.search(r'name="csrf_token" value="([0-9a-f]{64})"', index.text)
        assert token_match
        assert client.post("/ui/inquiries", data={"text": INQUIRY}).status_code == 403
        assert client.post("/ui/inquiries", data={"text": INQUIRY, "csrf_token": token_match.group(1)},
                           headers={"Origin": "http://evil.example"}).status_code == 403
        assert client.post("/ui/inquiries", data={"text": INQUIRY, "csrf_token": token_match.group(1)},
                           follow_redirects=False).status_code == 303
        assert client.post("/ui/logout", data={"csrf_token": token_match.group(1)},
                           follow_redirects=False).status_code == 303
        assert client.get("/", follow_redirects=False).status_code == 303
    finally:
        server.stop()
