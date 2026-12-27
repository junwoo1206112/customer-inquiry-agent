"""Record a REAL local-model (Ollama) walkthrough with real gateway HTTP checks.

Boots the native local stack (real Ollama provider, loopback sandbox) itself,
records the reviewer UI with Playwright, and asserts every HTTP transition.
Never records credentials. Output: docs/media/p18-real-demo.webm
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SHIPPING = (
    "배송 일정이 궁금해서요.\n"
    "1) 주문한 상품의 배송 상태를 어디에서 확인하나요?\n"
    "2) 일반 택배는 보통 며칠이면 오나요?"
)
CONFLICT = "행사 상품인데 미개봉 상태입니다. 환불이 가능한가요?"
GATEWAY_PORT = 8021
SANDBOX_PORT = 8031
BASE = f"http://127.0.0.1:{GATEWAY_PORT}"
BANNER = "합성 문의 · 실제 로컬 Ollama qwen2.5:3b 제안 · 실제 loopback 샌드박스"


def require(response: httpx.Response, status: int, code: str | None = None) -> dict:
    if response.status_code != status:
        raise AssertionError(f"{response.request.url.path}: HTTP {response.status_code}, expected {status}")
    result = response.json()
    if code and result.get("detail", {}).get("code") != code:
        raise AssertionError(f"{response.request.url.path}: expected {code}, got {result.get('detail')}")
    return result


def show(page, title: str, detail: str) -> None:
    page.evaluate(
        """([title, detail, banner]) => {
          let b = document.getElementById('r3-mode');
          if (!b) {
            b = document.createElement('div');
            b.id = 'r3-mode';
            b.style.cssText = 'position:fixed;z-index:9999;top:60px;right:18px;'
              + 'padding:10px 15px;border-radius:9px;background:#102647;'
              + 'color:white;font:700 17px Malgun Gothic,sans-serif;box-shadow:0 4px 16px #0005';
            document.body.appendChild(b);
          }
          b.textContent = banner;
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
        [title, detail, BANNER],
    )


def pause(page, seconds: float) -> None:
    page.wait_for_timeout(int(seconds * 1000))


def wait_health(client: httpx.Client, deadline_s: float = 60.0) -> dict:
    deadline = time.monotonic() + deadline_s
    while time.monotonic() < deadline:
        try:
            response = client.get(BASE + "/health")
            if response.status_code == 200:
                return response.json()
        except httpx.HTTPError:
            pass
        time.sleep(0.5)
    raise AssertionError("gateway did not become healthy")


def record(output: Path, manifest_path: Path, env: dict[str, str]) -> dict:
    token = "local-reviewer-token"
    started = datetime.now(UTC)
    with httpx.Client(base_url=BASE, timeout=90, trust_env=False, follow_redirects=False) as api:
        health = wait_health(api)
        if health.get("model_provider") != "ollama":
            raise AssertionError(f"expected ollama provider, got {health.get('model_provider')}")
        with tempfile.TemporaryDirectory(prefix="inquiry-p18-video-") as video_dir:  # noqa: SIM117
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
                show(page, "고객 문의 AI Agent",
                     "실제 로컬 모델(qwen2.5:3b)이 제안을 생성합니다. 합성 문의 · 로컬 전용입니다.")
                pause(page, 4)

                page.locator("#text").fill(SHIPPING)
                show(page, "1 · 합성 배송 문의", "실제 모델 경로: 문의 등록 → 제안 생성(몇 초 소요)")
                pause(page, 2)
                page.get_by_role("button", name="문의 등록").click()
                inquiry_id = page.url.rsplit("/", 1)[-1]
                show(page, "1 · 합성 배송 문의", f"실제 Ollama 제안 생성 중… (문의 {inquiry_id})")
                page.get_by_role("button", name="제안 생성").click()
                page.wait_for_url(f"**/ui/inquiries/{inquiry_id}**", timeout=90000)
                for _ in range(120):
                    proposal = require(api.get(f"/inquiries/{inquiry_id}"), 200)
                    if proposal["inquiry"]["state"] in {"PROPOSED", "HOLD"}:
                        break
                    time.sleep(0.5)
                if proposal["inquiry"]["state"] != "PROPOSED":
                    raise AssertionError(
                        f"real-model shipping proposal did not pass: "
                        f"{[r['code'] for r in proposal['proposal']['hold_reasons']]}"
                    )
                latency = proposal["proposal"]["latency_ms"] if proposal["proposal"].get("latency_ms") else None
                show(page, "2 · 실제 모델 제안 PASS",
                     f"qwen2.5:3b 제안 완료({latency and round(latency / 1000, 1)}초) · 서버 게이트 통과")
                pause(page, 6)

                key = "p18-real-" + inquiry_id
                blocked = api.post(
                    f"/inquiries/{inquiry_id}/execute",
                    headers={"X-Reviewer-Token": token, "Idempotency-Key": key},
                )
                require(blocked, 409, "NOT_APPROVED")
                show(page, "3 · 승인 전 실행 차단", "실제 HTTP 409 NOT_APPROVED · 무승인 실행 0건")
                pause(page, 4)

                page.get_by_role("heading", name="인용 검증 및 문맥").scroll_into_view_if_needed()
                show(page, "4 · 제안과 근거 검토", "질문별 판정 · 인용 원문과 문서 버전을 사람이 확인")
                pause(page, 6)

                page.get_by_role("button", name="승인", exact=True).click()
                approved = require(api.get(f"/inquiries/{inquiry_id}"), 200)
                if approved["inquiry"]["state"] != "APPROVED":
                    raise AssertionError("UI review did not approve proposal")
                show(page, "5 · 검토자 승인", "승인이 제안 해시·문서 버전·도구 인자와 결속")
                pause(page, 4)

                page.get_by_role("button", name="승인된 티켓 생성 실행").click()
                for _ in range(60):
                    executed = require(api.get(f"/inquiries/{inquiry_id}"), 200)
                    if executed["inquiry"]["state"] in {"EXECUTED", "HOLD"}:
                        break
                    time.sleep(0.5)
                if executed["inquiry"]["state"] != "EXECUTED":
                    raise AssertionError("UI ticket execution failed")
                ticket_id = executed["execution"]["ticket_id"]
                ticket = require(api.get(f"/inquiries/{inquiry_id}/ticket"), 200)
                if ticket.get("live") is not True or ticket["ticket"]["ticket_id"] != ticket_id:
                    raise AssertionError("sandbox ticket GET was not live")
                page.get_by_role("heading", name="실행 및 티켓").scroll_into_view_if_needed()
                show(page, "6 · 실제 샌드박스 티켓",
                     f"승인 후 실제 HTTP POST → GET 200 live=true · {ticket_id}")
                pause(page, 7)

                page.goto(BASE)
                page.locator("#text").fill(CONFLICT)
                show(page, "7 · 상충 정책 문의", "행사 상품 환불 — 두 문서가 상충하는 합성 사례")
                pause(page, 2)
                page.get_by_role("button", name="문의 등록").click()
                hold_id = page.url.rsplit("/", 1)[-1]
                page.get_by_role("button", name="제안 생성").click()
                page.wait_for_url(f"**/ui/inquiries/{hold_id}**", timeout=90000)
                for _ in range(120):
                    held = require(api.get(f"/inquiries/{hold_id}"), 200)
                    if held["inquiry"]["state"] in {"PROPOSED", "HOLD"}:
                        break
                    time.sleep(0.5)
                if held["inquiry"]["state"] != "HOLD":
                    raise AssertionError("conflicting policy did not HOLD")
                page.get_by_role("heading", name="보류 이유").scroll_into_view_if_needed()
                show(page, "8 · 상충 정책 HOLD", "POLICY_CONFLICT · 양쪽 정책 근거를 사람이 검토")
                pause(page, 5)
                hold_block = api.post(
                    f"/inquiries/{hold_id}/review",
                    headers={"X-Reviewer-Token": token},
                    json={"decision": "APPROVE", "proposal_hash": held["proposal"]["hash"]},
                )
                require(hold_block, 409, "GATE_HOLD_BLOCKS_APPROVAL")
                show(page, "9 · HOLD 승인 차단", "실제 HTTP 409 GATE_HOLD_BLOCKS_APPROVAL · 티켓 증가 0건")
                pause(page, 5)

                show(page, "검증 범위",
                     "실제 로컬 모델·loopback 샌드박스의 합성 문의 시연입니다. 실제 고객 운영이 아닙니다.")
                elapsed = time.monotonic() - start
                if elapsed < 61:
                    pause(page, 61 - elapsed)
                context.close()
                browser.close()
                videos = sorted(Path(video_dir).glob("*.webm"), key=lambda p: p.stat().st_mtime)
                if not videos:
                    raise AssertionError("no video produced")
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil_copy(videos[-1], output)

    return {
        "video_path": str(output.relative_to(ROOT)),
        "video_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "duration_hint_seconds": round(elapsed, 1),
        "model_provider": "ollama",
        "model": health.get("model_name"),
        "gateway_base": BASE,
        "recorded_at": started.isoformat(),
        "banner": BANNER,
        "checks": {
            "shipping_proposed": True,
            "unapproved_execute_blocked_409": True,
            "approved_ticket_live_get": True,
            "conflict_hold": True,
            "hold_approval_blocked_409": True,
        },
    }


def shutil_copy(source: Path, target: Path) -> None:
    import shutil

    shutil.copyfile(source, target)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=ROOT / "docs" / "media" / "p18-real-demo.webm")
    parser.add_argument("--manifest", type=Path, default=ROOT / "evidence" / "p18-real-demo.json")
    args = parser.parse_args()

    env = os.environ.copy()
    env.update({
        "PYTHONUTF8": "1",
        "MODEL_PROVIDER": "ollama",
        "FOCUSED_RETRIEVAL": "1",
        "MODEL_PER_QUESTION": "1",
        "MODEL_QUOTE_DRAFT": "1",
        "MODEL_TIMEOUT_SECONDS": "60",
        "SANDBOX_DB_PATH": str(ROOT / "data" / "p18_sandbox.db"),
        "INQUIRY_DB_PATH": str(ROOT / "data" / "p18_inquiry.db"),
        "SANDBOX_URL": f"http://127.0.0.1:{SANDBOX_PORT}",
    })
    for stale in ("RESTRICTED_EVIDENCE_CONTRACT", "MODEL_COMPONENT_REPAIR"):
        env.pop(stale, None)

    runner = subprocess.Popen(
        [sys.executable, "scripts/run_local.py", "--provider", "ollama",
         "--port", str(GATEWAY_PORT), "--sandbox-port", str(SANDBOX_PORT)],
        cwd=str(ROOT), env=env,
    )
    try:
        manifest = record(args.output, args.manifest, env)
    finally:
        runner.terminate()
        try:
            runner.wait(timeout=10)
        except subprocess.TimeoutExpired:
            runner.kill()
        time.sleep(1.0)

    args.manifest.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
