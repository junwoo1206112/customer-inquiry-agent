from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.providers import FixtureProvider
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, SpySandbox, make_settings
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


def build_app(tmp_path: Path, *, corpus_dir: Path = CORPUS_SRC, provider=None, spy=None):
    spy = spy or SpySandbox()
    settings = make_settings(tmp_path, corpus_dir)
    app = create_app(settings, provider=provider or shipping_provider(), sandbox=spy)
    return app, TestClient(app), spy


def create_proposed(client: TestClient) -> tuple[str, dict]:
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    data = client.post(f"/inquiries/{inquiry['id']}/propose").json()
    assert data["inquiry"]["state"] == "PROPOSED"
    return inquiry["id"], data


def approve(client: TestClient, inquiry_id: str, proposal_hash: str):
    return client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": proposal_hash},
        headers=HEADERS,
    )


def test_ci04_review_requires_valid_token_and_matching_hash(tmp_path: Path) -> None:
    _, client, spy = build_app(tmp_path)
    inquiry_id, data = create_proposed(client)
    proposal_hash = data["proposal"]["hash"]
    body = {"decision": "APPROVE", "proposal_hash": proposal_hash}
    assert client.post(f"/inquiries/{inquiry_id}/review", json=body).status_code == 401
    assert client.post(
        f"/inquiries/{inquiry_id}/review", json=body, headers={"X-Reviewer-Token": "wrong"}
    ).status_code == 403
    mismatch = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "APPROVE", "proposal_hash": "0" * 64},
        headers=HEADERS,
    )
    assert mismatch.status_code == 409
    assert mismatch.json()["detail"]["code"] == "PROPOSAL_HASH_MISMATCH"
    assert client.get(f"/inquiries/{inquiry_id}").json()["inquiry"]["state"] == "PROPOSED"
    assert spy.create_calls == []


def test_ci04_unapproved_hold_and_rejected_execution_blocked(tmp_path: Path) -> None:
    _, client, spy = build_app(tmp_path)
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    # No proposal yet
    response = client.post(
        f"/inquiries/{inquiry['id']}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-no-proposal"},
    )
    assert response.status_code == 409
    inquiry_id, data = create_proposed(client)
    proposal_hash = data["proposal"]["hash"]
    # PROPOSED but not approved
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-proposed"},
    )
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "NOT_APPROVED"
    # Review HOLD then try approve/execute
    held = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "HOLD", "proposal_hash": proposal_hash},
        headers=HEADERS,
    )
    assert held.status_code == 200
    assert held.json()["inquiry"]["state"] == "HOLD"
    assert approve(client, inquiry_id, proposal_hash).status_code == 409
    assert client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-held"},
    ).status_code == 409
    # Re-propose from HOLD, reject, then execute blocked
    reproposed = client.post(f"/inquiries/{inquiry_id}/propose").json()
    new_hash = reproposed["proposal"]["hash"]
    rejected = client.post(
        f"/inquiries/{inquiry_id}/review",
        json={"decision": "REJECT", "proposal_hash": new_hash},
        headers=HEADERS,
    )
    assert rejected.status_code == 200
    assert rejected.json()["inquiry"]["state"] == "REJECTED"
    assert client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-rejected"},
    ).status_code == 409
    assert spy.create_calls == []
    events = client.get(f"/inquiries/{inquiry_id}/events").json()["events"]
    assert any(event["event_type"] == "REVIEW_RECORDED" for event in events)


def test_ci04_gate_hold_cannot_be_approved(tmp_path: Path) -> None:
    provider = FixtureProvider([])
    _, client, spy = build_app(tmp_path, provider=provider)
    inquiry = client.post("/inquiries", json={"text": INQUIRY, "synthetic": True}).json()
    data = client.post(f"/inquiries/{inquiry['id']}/propose").json()
    assert data["inquiry"]["state"] == "HOLD"
    response = approve(client, inquiry["id"], data["proposal"]["hash"])
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "GATE_HOLD_BLOCKS_APPROVAL"
    assert client.get(f"/inquiries/{inquiry['id']}").json()["inquiry"]["state"] == "HOLD"
    # REJECT/HOLD decisions are allowed on gate HOLD
    rejected = client.post(
        f"/inquiries/{inquiry['id']}/review",
        json={"decision": "REJECT", "proposal_hash": data["proposal"]["hash"]},
        headers=HEADERS,
    )
    assert rejected.status_code == 200
    assert rejected.json()["inquiry"]["state"] == "REJECTED"
    assert spy.create_calls == []


def test_ci04_approved_execution_dedup_and_key_conflict(tmp_path: Path) -> None:
    _, client, spy = build_app(tmp_path)
    inquiry_id, data = create_proposed(client)
    approved = approve(client, inquiry_id, data["proposal"]["hash"])
    assert approved.status_code == 200
    assert approved.json()["inquiry"]["state"] == "APPROVED"
    first = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-exec-1"},
    )
    assert first.status_code == 200
    payload = first.json()
    assert payload["inquiry"]["state"] == "EXECUTED"
    assert payload["duplicate"] is False
    assert payload["execution"]["ticket_id"] == "TKT-SPY"
    assert len(spy.create_calls) == 1
    assert spy.create_calls[0]["source_inquiry_id"] == inquiry_id
    duplicate = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-exec-1"},
    )
    assert duplicate.status_code == 200
    assert duplicate.json()["duplicate"] is True
    assert duplicate.json()["execution"]["ticket_id"] == "TKT-SPY"
    assert len(spy.create_calls) == 1
    other_key = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-exec-2"},
    )
    assert other_key.status_code == 409
    assert other_key.json()["detail"]["code"] == "IDEMPOTENCY_KEY_CONFLICT"
    assert len(spy.create_calls) == 1
    missing_key = client.post(f"/inquiries/{inquiry_id}/execute", headers=HEADERS)
    assert missing_key.status_code == 422


def test_ci04_approval_invalidated_by_corpus_change(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    import shutil

    shutil.copytree(CORPUS_SRC, corpus_dir)
    _, client, spy = build_app(tmp_path, corpus_dir=corpus_dir)
    inquiry_id, data = create_proposed(client)
    assert approve(client, inquiry_id, data["proposal"]["hash"]).status_code == 200

    doc_path = corpus_dir / "faq-shipping-001.json"
    doc = json.loads(doc_path.read_text(encoding="utf-8"))
    doc["version"] = "2026-12-16.1"
    doc["sections"][0]["text"] = doc["sections"][0]["text"] + " 변경된 정책 문구입니다."
    doc_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")

    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-stale-corpus"},
    )
    assert response.status_code == 409
    detail = response.json()["detail"]
    assert detail["code"] == "APPROVAL_INVALIDATED"
    assert "CORPUS_CHANGED" in detail["reasons"]
    after = client.get(f"/inquiries/{inquiry_id}").json()
    assert after["inquiry"]["state"] == "HOLD"
    assert spy.create_calls == []
    events = client.get(f"/inquiries/{inquiry_id}/events").json()["events"]
    assert events[-1]["event_type"] == "APPROVAL_INVALIDATED"
    # Re-proposal is allowed from the invalidated HOLD state and binds to the new corpus snapshot.
    reproposed = client.post(f"/inquiries/{inquiry_id}/propose")
    assert reproposed.status_code == 200
    assert reproposed.json()["inquiry"]["state"] == "PROPOSED"
    assert reproposed.json()["proposal"]["corpus_fingerprint"] != data["proposal"]["corpus_fingerprint"]


def test_ci04_approval_invalidated_by_payload_tampering(tmp_path: Path) -> None:
    app, client, spy = build_app(tmp_path)
    inquiry_id, data = create_proposed(client)
    assert approve(client, inquiry_id, data["proposal"]["hash"]).status_code == 200
    db_path = app.state.settings.db_path
    conn = sqlite3.connect(db_path)
    row = conn.execute(
        "SELECT id, payload_json FROM proposals WHERE inquiry_id = ?", (inquiry_id,)
    ).fetchone()
    payload = json.loads(row[1])
    payload["draft"] = "변조된 초안"
    conn.execute("UPDATE proposals SET payload_json = ? WHERE id = ?", (json.dumps(payload, ensure_ascii=False), row[0]))
    conn.commit()
    conn.close()
    response = client.post(
        f"/inquiries/{inquiry_id}/execute",
        headers={**HEADERS, "Idempotency-Key": "key-tamper"},
    )
    assert response.status_code == 409
    detail = response.json()["detail"]
    assert detail["code"] == "APPROVAL_INVALIDATED"
    assert "PROPOSAL_PAYLOAD_MISMATCH" in detail["reasons"]
    assert client.get(f"/inquiries/{inquiry_id}").json()["inquiry"]["state"] == "HOLD"
    assert spy.create_calls == []


def test_ci04_corpus_change_before_approval_blocks_approve(tmp_path: Path) -> None:
    corpus_dir = tmp_path / "corpus"
    import shutil

    shutil.copytree(CORPUS_SRC, corpus_dir)
    _, client, spy = build_app(tmp_path, corpus_dir=corpus_dir)
    inquiry_id, data = create_proposed(client)
    doc_path = corpus_dir / "faq-shipping-001.json"
    doc = json.loads(doc_path.read_text(encoding="utf-8"))
    doc["version"] = "2026-12-16.1"
    doc_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    response = approve(client, inquiry_id, data["proposal"]["hash"])
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "CORPUS_CHANGED"
    assert client.get(f"/inquiries/{inquiry_id}").json()["inquiry"]["state"] == "PROPOSED"
    assert spy.create_calls == []


def test_ci04_reviewer_identity_mismatch_and_reviewer_binding(tmp_path: Path) -> None:
    app, client, spy = build_app(tmp_path)
    inquiry_id, data = create_proposed(client)
    assert approve(client, inquiry_id, data["proposal"]["hash"]).status_code == 200
    service = app.state.service
    with pytest.raises(Exception) as exc:
        service.execute(inquiry_id, "other-reviewer", "key-other-reviewer")
    assert getattr(exc.value, "code", None) == "REVIEWER_MISMATCH"
    assert spy.create_calls == []
    review = client.get(f"/inquiries/{inquiry_id}").json()["reviews"][0]
    assert review["reviewer_id"] == "test-reviewer"
    assert len(review["bound_hash"]) == 64


def test_events_are_append_only_and_hash_chained(tmp_path: Path) -> None:
    app, client, _ = build_app(tmp_path)
    inquiry_id, _ = create_proposed(client)
    events = client.get(f"/inquiries/{inquiry_id}/events").json()["events"]
    assert len(events) == 2
    assert events[0]["prev_hash"] is None
    assert events[1]["prev_hash"] == events[0]["payload_hash"]
    conn = sqlite3.connect(app.state.settings.db_path)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE events SET event_type = 'TAMPERED' WHERE id = ?", (events[0]["id"],))
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM events WHERE id = ?", (events[0]["id"],))
    conn.close()
