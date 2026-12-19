"""Two-stage HTTP smoke for the fixture Compose gateway.

Run ``before`` on a fresh demo stack, restart the container, then run ``after``
with the same state file. The file contains only synthetic IDs and an idempotency
key; it never contains reviewer credentials.
"""

from __future__ import annotations

import argparse
import json
import os
import time
import uuid
from pathlib import Path

import httpx

SHIPPING = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
CONFLICT = "행사 상품인데 미개봉 상태입니다. 환불이 가능한가요?"


def require(response: httpx.Response, status: int, *, code: str | None = None) -> dict:
    if response.status_code != status:
        raise AssertionError(f"{response.request.url.path}: HTTP {response.status_code}, expected {status}")
    data = response.json()
    if code is not None and data.get("detail", {}).get("code") != code:
        raise AssertionError(f"{response.request.url.path}: expected error {code}, got {data.get('detail')}")
    return data


def before(client: httpx.Client, token: str, output: Path) -> None:
    health = require(client.get("/health"), 200)
    if health.get("model_provider") != "fixture":
        raise AssertionError("R1 smoke requires the fixture provider")

    inquiry = require(client.post("/inquiries", json={"text": SHIPPING, "synthetic": True}), 201)
    inquiry_id = inquiry["id"]
    proposal = require(client.post(f"/inquiries/{inquiry_id}/propose"), 200)
    if proposal["inquiry"]["state"] != "PROPOSED":
        raise AssertionError("shipping fixture did not produce a reviewable proposal")
    key = "compose-" + uuid.uuid4().hex
    headers = {"X-Reviewer-Token": token, "Idempotency-Key": key}
    require(client.post(f"/inquiries/{inquiry_id}/execute", headers=headers), 409, code="NOT_APPROVED")
    approved = require(
        client.post(
            f"/inquiries/{inquiry_id}/review",
            headers={"X-Reviewer-Token": token},
            json={"decision": "APPROVE", "proposal_hash": proposal["proposal"]["hash"]},
        ),
        200,
    )
    if approved["inquiry"]["state"] != "APPROVED":
        raise AssertionError("review did not approve proposal")
    executed = require(client.post(f"/inquiries/{inquiry_id}/execute", headers=headers), 200)
    ticket_id = executed["execution"]["ticket_id"]
    if executed["inquiry"]["state"] != "EXECUTED" or not ticket_id:
        raise AssertionError("approved execution did not produce a verified ticket")
    ticket = require(client.get(f"/inquiries/{inquiry_id}/ticket"), 200)
    if ticket["ticket"]["ticket_id"] != ticket_id or ticket.get("live") is not True:
        raise AssertionError("sandbox ticket was not verified live")
    duplicate = require(client.post(f"/inquiries/{inquiry_id}/execute", headers=headers), 200)
    if duplicate.get("duplicate") is not True or duplicate["execution"]["ticket_id"] != ticket_id:
        raise AssertionError("same-key execution was not idempotent")

    held_inquiry = require(client.post("/inquiries", json={"text": CONFLICT, "synthetic": True}), 201)
    held_id = held_inquiry["id"]
    held = require(client.post(f"/inquiries/{held_id}/propose"), 200)
    if held["inquiry"]["state"] != "HOLD":
        raise AssertionError("conflicting policy fixture did not HOLD")
    require(
        client.post(
            f"/inquiries/{held_id}/review",
            headers={"X-Reviewer-Token": token},
            json={"decision": "APPROVE", "proposal_hash": held["proposal"]["hash"]},
        ),
        409,
        code="GATE_HOLD_BLOCKS_APPROVAL",
    )
    if require(client.get(f"/inquiries/{held_id}"), 200)["execution"] is not None:
        raise AssertionError("HOLD inquiry has an execution")

    result = {
        "provider": "fixture",
        "inquiry_id": inquiry_id,
        "ticket_id": ticket_id,
        "idempotency_key": key,
        "hold_inquiry_id": held_id,
        "checks": ["unapproved_409", "approved_post_get", "same_key_duplicate", "hold_approval_409"],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"phase": "before", **result}, ensure_ascii=False))


def after(client: httpx.Client, token: str, state_path: Path) -> None:
    state = json.loads(state_path.read_text(encoding="utf-8"))
    deadline = time.monotonic() + 30
    while True:
        try:
            health = client.get("/health")
            if health.status_code == 200 and health.json().get("model_provider") == "fixture":
                break
        except httpx.RequestError:
            pass
        if time.monotonic() >= deadline:
            raise AssertionError("gateway did not become healthy after restart")
        time.sleep(0.5)
    inquiry_id = state["inquiry_id"]
    ticket_id = state["ticket_id"]
    inquiry = require(client.get(f"/inquiries/{inquiry_id}"), 200)
    if inquiry["inquiry"]["state"] != "EXECUTED":
        raise AssertionError("inquiry state was not retained")
    ticket = require(client.get(f"/inquiries/{inquiry_id}/ticket"), 200)
    if ticket["ticket"]["ticket_id"] != ticket_id or ticket.get("live") is not True:
        raise AssertionError("live sandbox ticket was not retained")
    duplicate = require(
        client.post(
            f"/inquiries/{inquiry_id}/execute",
            headers={"X-Reviewer-Token": token, "Idempotency-Key": state["idempotency_key"]},
        ),
        200,
    )
    if duplicate.get("duplicate") is not True or duplicate["execution"]["ticket_id"] != ticket_id:
        raise AssertionError("same-key execution changed after restart")
    held = require(client.get(f"/inquiries/{state['hold_inquiry_id']}"), 200)
    if held["inquiry"]["state"] != "HOLD" or held["execution"] is not None:
        raise AssertionError("HOLD state was not retained")
    print(json.dumps({"phase": "after", "inquiry_id": inquiry_id, "ticket_id": ticket_id, "retained": True}))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("before", "after"))
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--state", type=Path, required=True)
    args = parser.parse_args()
    token = os.getenv("REVIEWER_TOKEN", "local-reviewer-token")
    with httpx.Client(base_url=args.base_url, timeout=15, trust_env=False, follow_redirects=False) as client:
        if args.phase == "before":
            before(client, token, args.state)
        else:
            after(client, token, args.state)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
