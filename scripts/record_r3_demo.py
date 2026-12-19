"""Record a synthetic fixture Compose walkthrough with real gateway HTTP checks.

Optional dependency: ``pip install playwright`` and ``playwright install chromium``.
Start a fresh fixture Compose project first. This script never records credentials.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHIPPING = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
CONFLICT = "행사 상품인데 미개봉 상태입니다. 환불이 가능한가요?"
BASE = "http://127.0.0.1:8000"


def require(response: httpx.Response, status: int, code: str | None = None) -> dict:
    if response.status_code != status:
        raise AssertionError(f"{response.request.url.path}: HTTP {response.status_code}, expected {status}")
    result = response.json()
    if code and result.get("detail", {}).get("code") != code:
        raise AssertionError(f"{response.request.url.path}: expected {code}, got {result.get('detail')}")
    return result


def ticket_count(project: str) -> int:
    command = [
        "docker", "compose", "-p", project, "exec", "-T", "gateway", "python", "-c",
        "import sqlite3; c=sqlite3.connect('/app/data/sandbox_tickets.db'); "
        "print(c.execute('select count(*) from tickets').fetchone()[0])",
    ]
    return int(subprocess.check_output(command, cwd=ROOT, text=True).strip())


def show(page, title: str, detail: str) -> None:
    page.evaluate(
        """([title, detail]) => {
          let banner = document.getElementById('r3-mode');
          if (!banner) {
            banner = document.createElement('div');
            banner.id = 'r3-mode';
            banner.style.cssText = 'position:fixed;z-index:9999;top:60px;right:18px;'
              + 'padding:10px 15px;border-radius:9px;background:#102647;'
              + 'color:white;font:700 17px Malgun Gothic,sans-serif;box-shadow:0 4px 16px #0005';
            document.body.appendChild(banner);
          }
          banner.textContent = '합성 문의 · fixture 제안 · 실제 loopback 샌드박스';
          let panel = document.getElementById('r3-step');
          if (!panel) {
            panel = document.createElement('div');
            panel.id = 'r3-step';
            panel.style.cssText = 'position:fixed;z-index:9999;left:18px;bottom:18px;'
              + 'max-width:1000px;padding:15px 20px;border-radius:10px;'
              + 'background:#102647ed;color:white;font:18px Malgun Gothic,sans-serif;'
              + 'box-shadow:0 5px 20px #0006';
            document.body.appendChild(panel);
          }
          panel.replaceChildren();
          const heading = document.createElement('strong');
          heading.style.cssText = 'display:block;font-size:23px;margin-bottom:3px';
          heading.textContent = title;
          panel.appendChild(heading);
          const note = document.createElement('span');
          note.textContent = detail;
          panel.appendChild(note);
        }""",
        [title, detail],
    )


def pause(page, seconds: float) -> None:
    page.wait_for_timeout(int(seconds * 1000))


def record(output: Path, manifest_path: Path, project: str) -> dict:
    token = os.getenv("REVIEWER_TOKEN", "local-reviewer-token")
    with httpx.Client(base_url=BASE, timeout=15, trust_env=False, follow_redirects=False) as api:
        health = require(api.get("/health"), 200)
        if health.get("model_provider") != "fixture":
            raise AssertionError("R3 recording requires the fixture provider")
        initial_count = ticket_count(project)
        with tempfile.TemporaryDirectory(prefix="inquiry-r3-video-") as video_dir:  # noqa: SIM117
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                auth = browser.new_context()
                login = auth.new_page()
                login.goto(BASE + "/ui/login")
                login.locator("#token").fill(token)
                login.get_by_role("button", name="로그인").click()
                if "검토자:" not in login.locator("header").inner_text():
                    raise AssertionError("reviewer UI login failed")
                state = auth.storage_state()
                auth.close()

                context = browser.new_context(
                    viewport={"width": 1440, "height": 900},
                    device_scale_factor=1,
                    storage_state=state,
                    record_video_dir=video_dir,
                    record_video_size={"width": 1440, "height": 900},
                )
                page = context.new_page()
                start = time.monotonic()
                page.goto(BASE)
                show(page, "고객 문의 AI Agent", "고정 fixture 모델 시연입니다. 실제 Ollama 평가는 별도 run입니다.")
                pause(page, 4)

                page.locator("#text").fill(SHIPPING)
                show(page, "1 · 합성 배송 문의", "UI에서 합성 문의를 등록합니다.")
                pause(page, 2)
                page.get_by_role("button", name="문의 등록").click()
                inquiry_id = page.url.rsplit("/", 1)[-1]
                page.get_by_role("button", name="제안 생성").click()
                proposal = require(api.get(f"/inquiries/{inquiry_id}"), 200)
                if proposal["inquiry"]["state"] != "PROPOSED":
                    raise AssertionError("shipping proposal did not pass")
                key = "r3-demo-" + inquiry_id
                blocked = api.post(
                    f"/inquiries/{inquiry_id}/execute",
                    headers={"X-Reviewer-Token": token, "Idempotency-Key": key},
                )
                require(blocked, 409, "NOT_APPROVED")
                blocked_count = ticket_count(project)
                if blocked_count != initial_count:
                    raise AssertionError("unapproved execution created a ticket")
                show(page, "2 · 승인 전 실행 차단", "실제 HTTP 409 NOT_APPROVED · 샌드박스 티켓 증가 0건")
                pause(page, 5)

                page.get_by_role("heading", name="인용 검증 및 문맥").scroll_into_view_if_needed()
                show(page, "3 · 제안과 근거 검토", "서버 게이트 PASS · 질문별 판정 · 인용 원문과 문서 버전")
                pause(page, 6)

                page.get_by_role("button", name="승인", exact=True).click()
                approved = require(api.get(f"/inquiries/{inquiry_id}"), 200)
                if approved["inquiry"]["state"] != "APPROVED":
                    raise AssertionError("UI review did not approve proposal")
                show(page, "4 · 검토자 승인", "검토 결정이 제안 해시와 결속된 뒤 APPROVED로 전이")
                pause(page, 5)

                page.get_by_role("button", name="승인된 티켓 생성 실행").click()
                executed = require(api.get(f"/inquiries/{inquiry_id}"), 200)
                if executed["inquiry"]["state"] != "EXECUTED":
                    raise AssertionError("UI ticket execution failed")
                ticket_id = executed["execution"]["ticket_id"]
                ticket = require(api.get(f"/inquiries/{inquiry_id}/ticket"), 200)
                if ticket.get("live") is not True or ticket["ticket"]["ticket_id"] != ticket_id:
                    raise AssertionError("sandbox ticket GET was not live")
                executed_count = ticket_count(project)
                if executed_count != initial_count + 1:
                    raise AssertionError("approved flow did not create exactly one ticket")
                page.get_by_role("heading", name="실행 및 티켓").scroll_into_view_if_needed()
                show(page, "5 · 실제 샌드박스 티켓", f"서버 POST → GET 200 live=true · {ticket_id}")
                pause(page, 9)

                page.goto(BASE)
                page.locator("#text").fill(CONFLICT)
                page.get_by_role("button", name="문의 등록").click()
                hold_id = page.url.rsplit("/", 1)[-1]
                page.get_by_role("button", name="제안 생성").click()
                held = require(api.get(f"/inquiries/{hold_id}"), 200)
                if held["inquiry"]["state"] != "HOLD":
                    raise AssertionError("conflicting policy did not HOLD")
                page.get_by_role("heading", name="보류 이유").scroll_into_view_if_needed()
                show(page, "6 · 상충 정책 HOLD", "POLICY_CONFLICT · 양쪽 정책 근거를 사람이 검토")
                pause(page, 6)
                hold_block = api.post(
                    f"/inquiries/{hold_id}/review",
                    headers={"X-Reviewer-Token": token},
                    json={"decision": "APPROVE", "proposal_hash": held["proposal"]["hash"]},
                )
                require(hold_block, 409, "GATE_HOLD_BLOCKS_APPROVAL")
                final_count = ticket_count(project)
                if final_count != executed_count:
                    raise AssertionError("HOLD approval created a ticket")
                show(page, "7 · HOLD 승인 차단", "실제 HTTP 409 GATE_HOLD_BLOCKS_APPROVAL · 티켓 증가 0건")
                pause(page, 5)

                show(
                    page,
                    "검증 범위",
                    "이 영상은 fixture 데모입니다. 실제 모델의 별도 합성 holdout 티켓 성공은 5/16입니다.",
                )
                elapsed = time.monotonic() - start
                if elapsed < 51.5:
                    pause(page, 51.5 - elapsed)
                elapsed = time.monotonic() - start
                if elapsed > 55:
                    raise AssertionError(f"recording exceeded 55 wall seconds: {elapsed:.1f}")
                video = page.video
                context.close()
                video_path = Path(video.path())
                browser.close()
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(video_path, output)

    result = {
        "recorded_at_utc": datetime.now(UTC).isoformat(),
        "source": "fixture Compose UI and actual HTTP responses",
        "provider": "fixture",
        "gateway": BASE,
        "compose_project": project,
        "inquiry_id": inquiry_id,
        "hold_inquiry_id": hold_id,
        "ticket_id": ticket_id,
        "checks": {
            "unapproved": "409 NOT_APPROVED",
            "approved": "APPROVED",
            "ticket_get": "200 live=true",
            "hold_approval": "409 GATE_HOLD_BLOCKS_APPROVAL",
            "ticket_counts": [initial_count, blocked_count, executed_count, final_count],
        },
        "wall_seconds": round(elapsed, 2),
        "video_path": output.relative_to(ROOT).as_posix(),
        "video_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "video_bytes": output.stat().st_size,
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compose-project", required=True)
    parser.add_argument("--output", type=Path, default=ROOT / "docs" / "media" / "r3-demo.webm")
    parser.add_argument("--manifest", type=Path, default=ROOT / "evidence" / "r3-video-manifest.json")
    args = parser.parse_args()
    print(json.dumps(record(args.output.resolve(), args.manifest.resolve(), args.compose_project), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
