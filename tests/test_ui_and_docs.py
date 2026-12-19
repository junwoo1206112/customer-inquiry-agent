from __future__ import annotations

import re
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app
from tests.conftest import CORPUS_SRC, REVIEWER_TOKEN, make_settings
from tests.helpers import provider_from_file

INQUIRY = "어제 주문한 상품이 아직 배송 중입니다. 배송 상태는 어디에서 확인하나요?"
PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_ui_login_review_and_execute_flow(tmp_path: Path, sandbox_server) -> None:
    settings = make_settings(
        tmp_path,
        CORPUS_SRC,
        sandbox_url=sandbox_server["url"],
        sandbox_token=sandbox_server["token"],
    )
    app = create_app(settings, provider=provider_from_file())
    client = TestClient(app)
    index = client.get("/")
    assert index.status_code == 200
    assert "합성 데이터" in index.text
    assert "합성 고객 문의 목록" in index.text

    created = client.post("/ui/inquiries", data={"text": INQUIRY}, follow_redirects=False)
    assert created.status_code == 303
    detail_url = created.headers["location"]
    inquiry_id = detail_url.rsplit("/", 1)[-1]
    detail = client.get(detail_url)
    assert detail.status_code == 200
    assert "제안 생성" in detail.text

    proposed = client.post(f"/ui/inquiries/{inquiry_id}/propose", follow_redirects=False)
    assert proposed.status_code == 303
    detail = client.get(detail_url)
    assert "배송 상태 확인 문의" in detail.text or "배송 조회 방법" in detail.text
    assert "PASS" in detail.text
    assert "<mark>" in detail.text
    # Not logged in: review form is not rendered, login link shown.
    assert "검토자 로그인" in detail.text
    assert 'name="proposal_hash"' not in detail.text

    wrong_login = client.post("/ui/login", data={"token": "wrong"})
    assert wrong_login.status_code == 401

    login = client.post(
        "/ui/login", data={"token": REVIEWER_TOKEN}, follow_redirects=False
    )
    assert login.status_code == 303
    assert "reviewer_session" in client.cookies

    detail = client.get(detail_url)
    match = re.search(r'name="proposal_hash" value="([0-9a-f]{64})"', detail.text)
    assert match, detail.text[:2000]
    proposal_hash = match.group(1)
    reviewed = client.post(
        f"/ui/inquiries/{inquiry_id}/review",
        data={"decision": "APPROVE", "proposal_hash": proposal_hash},
        follow_redirects=False,
    )
    assert reviewed.status_code == 303
    detail = client.get(detail_url)
    assert "APPROVED" in detail.text
    key_match = re.search(r'name="idempotency_key" value="([^"]+)"', detail.text)
    assert key_match
    idempotency_key = key_match.group(1)

    executed = client.post(
        f"/ui/inquiries/{inquiry_id}/execute",
        data={"idempotency_key": idempotency_key},
        follow_redirects=False,
    )
    assert executed.status_code == 303
    detail = client.get(detail_url)
    assert "EXECUTED" in detail.text
    assert "TKT-" in detail.text
    assert "승인된 티켓 생성 실행" not in detail.text
    assert "감사 이벤트" in detail.text

    assert client.post("/ui/logout", follow_redirects=False).status_code == 303
    assert client.get(detail_url).status_code == 200


def test_ui_hold_page_shows_reasons_and_conflict_evidence(tmp_path: Path) -> None:
    settings = make_settings(tmp_path, CORPUS_SRC)
    app = create_app(settings, provider=provider_from_file())
    client = TestClient(app)
    conflict_text = "행사 상품인데 미개봉 상태입니다. 환불이 가능한가요?"
    created = client.post("/ui/inquiries", data={"text": conflict_text}, follow_redirects=False)
    inquiry_id = created.headers["location"].rsplit("/", 1)[-1]
    client.post(f"/ui/inquiries/{inquiry_id}/propose")
    detail = client.get(f"/ui/inquiries/{inquiry_id}")
    assert "HOLD" in detail.text
    assert "POLICY_CONFLICT" in detail.text
    assert "상충 정책 근거" in detail.text
    assert "policy-refund-002" in detail.text
    assert "faq-refund-003" in detail.text
    # Login and verify HOLD cannot be approved in UI.
    client.post("/ui/login", data={"token": REVIEWER_TOKEN})
    detail = client.get(f"/ui/inquiries/{inquiry_id}")
    assert "게이트 보류 상태는 승인할 수 없습니다" in detail.text
    assert 'value="APPROVE"' not in detail.text
    assert 'value="REJECT"' in detail.text


def test_ui_pii_and_synthetic_guard_error(tmp_path: Path) -> None:
    settings = make_settings(tmp_path, CORPUS_SRC)
    app = create_app(settings, provider=provider_from_file())
    client = TestClient(app)
    response = client.post("/ui/inquiries", data={"text": "010-1234-5678로 연락 주세요"})
    assert response.status_code == 422
    assert "이메일·전화번호·주민등록번호" in response.text


def test_openspec_artifacts_use_parseable_requirement_headers() -> None:
    change = PROJECT_ROOT / "openspec" / "changes" / "build-customer-inquiry-agent"
    spec = (change / "specs" / "inquiry-workflow" / "spec.md").read_text(encoding="utf-8")
    assert spec.startswith("## ADDED Requirements\n")
    requirements = re.findall(r"^### Requirement: (.+)$", spec, flags=re.MULTILINE)
    assert requirements and all(req.startswith(f"CI-0{i}") for i, req in enumerate(requirements, start=1))
    assert len(requirements) == 6
    for block in re.split(r"^### Requirement: ", spec, flags=re.MULTILINE)[1:]:
        assert "SHALL" in block or "MUST" in block
        assert "#### Scenario:" in block
    assert "#### Scenario:" in spec
    assert (change / ".openspec.yaml").is_file()
    assert (PROJECT_ROOT / "openspec" / "config.yaml").is_file()
    for name in ("proposal.md", "design.md", "tasks.md"):
        assert (change / name).is_file()
