"""Build locked P11.5 synthetic development cases; no customer records."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "datasets_p115"
VERSION = "dataset-p115-isolated-action-2026-12-26.1"

# The first two rows are the only preassigned action targets. The rest are controls.
CASES = [
    ("action-shipping-target", "택배 조회와 도착 기간을 함께 묻습니다.\n1) 주문 상세에서 송장 번호 및 배송 상태를 보는 메뉴는 어디인가요?\n2) 일반 택배 상품은 결제 완료 뒤 보통 몇 영업일 안에 배송되나요?", "shipping", [("faq-shipping-001", "tracking"), ("faq-shipping-001", "delivery-time")]),
    ("action-account-target", "계정 사용 절차 두 가지가 궁금합니다.\n1) 비밀번호를 잃어버렸다면 로그인 화면의 어느 메뉴에서 다시 설정하나요?\n2) 진행 중인 주문이 있는데 마이페이지의 회원 정보에서 바로 탈퇴할 수 있나요?", "other", [("faq-account-001", "login-help"), ("faq-account-001", "account-withdraw")]),
    ("supported-payment-control", "결제 확인과 상담 처리 안내를 묻습니다.\n1) 가상계좌에 돈을 넣은 뒤 입금 확인까지 최대 어느 정도 걸리나요?\n2) 접수한 상담 티켓을 담당자가 확인하는 데 영업일로 며칠이 필요한가요?", "other", [("faq-payment-001", "payment-methods"), ("policy-support-001", "ticket-hours")]),
    ("supported-order-control", "주문 취소와 발송 뒤 옵션 처리를 묻습니다.\n1) 결제는 끝났지만 배송 준비가 시작되지 않았다면 주문 상세에서 취소할 수 있나요?\n2) 상품을 이미 발송했다면 주문 옵션 변경을 계속 요청할 수 있나요?", "order_change", [("policy-order-change-001", "cancel-before-shipping"), ("policy-order-change-001", "change-after-shipping")]),
    ("unsupported-payment-control", "영수증과 결제 알림을 함께 묻습니다.\n1) 세금계산서는 결제 후 주문 상세의 어느 메뉴에서 신청하나요?\n2) 카드 결제 승인 알림 문자는 정확히 몇 분 뒤 발송되나요?", "other", [("faq-payment-001", "receipt"), None]),
    ("unsupported-order-control", "발송 뒤 변경과 창고 작업을 확인합니다.\n1) 상품 발송 이후에 주문 옵션을 수정할 수 있나요?\n2) 창고 작업자가 매일 주문을 마감하는 시각은 몇 시인가요?", "order_change", [("policy-order-change-001", "change-after-shipping"), None]),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = []
    for index, (group, inquiry, category, refs) in enumerate(CASES, 1):
        supported = all(refs)
        rows.append({
            "id": f"p115-dev-{index:03d}", "template_id": f"template-p115-{index:03d}-v1",
            "diagnostic_group": group, "text": inquiry, "split": "dev", "synthetic": True,
            "version": VERSION, "author": "ai-assisted-synthetic-p115",
            "expected_category": category, "question_count": 2,
            "expected_questions": [{"index": i, "status": "SUPPORTED" if ref else "UNSUPPORTED"}
                                   for i, ref in enumerate(refs)],
            "allowed_evidence": [{"doc_id": ref[0], "section_id": ref[1]} for ref in refs if ref],
            "expected_state": "PROPOSED" if supported else "HOLD",
            "expected_hold_reason_codes": [] if supported else ["QUESTION_UNSUPPORTED"],
            "expect_ticket_action": bool(supported),
            "question_evidence": [{"index": i, "refs": [{"doc_id": ref[0], "section_id": ref[1]}] if ref else []}
                                  for i, ref in enumerate(refs)],
        })
    dev = ("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows) + "\n").encode()
    (OUT / "dev.jsonl").write_bytes(dev)
    (OUT / "holdout.jsonl").write_bytes(b"")
    manifest = {
        "version": VERSION, "author": "ai-assisted-synthetic-p115", "synthetic": True,
        "license": "CC0-1.0", "purpose": "development diagnosis only; no promotion holdout",
        "human_gold_review": False, "source": "New AI-authored P11.5 controls; no customer data",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": len(rows), "sha256": hashlib.sha256(dev).hexdigest()},
            "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": hashlib.sha256(b"").hexdigest()},
        },
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
