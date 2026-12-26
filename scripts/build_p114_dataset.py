"""Generate locked P11.4 synthetic development controls, never customer records."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "datasets_p114"
VERSION = "dataset-p114-component-interactions-2026-12-26.1"

# Each gold section directly answers the question; None means the entire corpus lacks an answer.
CASES = [
    ("S-쿠폰-부정", "쿠폰 적용과 상품 화면을 확인합니다.\n1) 주문이 완료된 다음 다른 할인 쿠폰으로 바꿀 수 있나요?\n2) 상품 상세 페이지의 현재 재고 상태는 어디에서 확인하나요?", "product", [("faq-product-001", "coupon-use"), ("faq-product-001", "stock-info")]),
    ("S-개봉-부정", "환불 가능 조건과 처리 기간을 확인합니다.\n1) 포장을 개봉한 상품을 단순 변심으로 환불받을 수 있나요?\n2) 회수와 검수를 마친 뒤 환불금 처리에는 영업일 기준 며칠이 걸리나요?", "refund", [("faq-refund-001", "opened-refund"), ("policy-refund-002", "refund-process")]),
    ("A-보증-재고", "상품 지원 항목 두 가지를 확인합니다.\n1) 전자제품 무상 품질보증은 구매일로부터 얼마 동안인가요?\n2) 재입고 알림은 상품 화면의 어디에서 신청하나요?", "product", [("faq-product-001", "warranty"), ("faq-product-001", "stock-info")]),
    ("A-결제-상담", "결제와 상담 기간 두 가지를 확인합니다.\n1) 가상계좌 입금 확인에 최대 몇 영업일이 필요한가요?\n2) 접수된 상담 티켓은 담당자가 영업일 기준 언제 확인하나요?", "other", [("faq-payment-001", "payment-methods"), ("policy-support-001", "ticket-hours")]),
    ("C-재입고-시각", "보증 안내와 알림 시각을 확인합니다.\n1) 전자제품 무상 품질보증 기간은 몇 년인가요?\n2) 재입고 알림은 매일 정확히 몇 시에 발송되나요?", "product", [("faq-product-001", "warranty"), None]),
    ("C-환불-은행", "미개봉 환불과 송금 정보를 확인합니다.\n1) 미개봉 상품의 환불 신청 마감은 배송 완료일부터 며칠 뒤인가요?\n2) 환불금 송금에 사용하는 은행 이름은 무엇인가요?", "refund", [("faq-refund-001", "unopened-refund"), None]),
    ("K-주문-통제", "주문 변경 정책을 두 시점에서 확인합니다.\n1) 배송 준비 전에는 주문 상세에서 취소를 요청할 수 있나요?\n2) 발송된 뒤에는 주문 옵션을 수정할 수 있나요?", "order_change", [("policy-order-change-001", "cancel-before-shipping"), ("policy-order-change-001", "change-after-shipping")]),
    ("C-상담-근무", "계정 복구와 상담 근무 시간을 확인합니다.\n1) 비밀번호를 잊은 경우 로그인 화면의 어떤 메뉴를 이용하나요?\n2) 상담 담당자가 휴무일에 근무를 시작하는 시각은 몇 시인가요?", "other", [("faq-account-001", "login-help"), None]),
    ("X-배송-갱신", "상담 기록과 배송 조회 주기를 확인합니다.\n1) 상담 티켓은 어떤 목적으로 기록되나요?\n2) 배송 조회 정보는 몇 분 간격으로 자동 갱신되나요?", "other", [("policy-support-001", "ticket-scope"), None]),
    ("X-영수증-이메일", "미개봉 환불과 영수증 전송 시간을 확인합니다.\n1) 미개봉 상품의 환불 요청 기한은 배송 완료일부터 며칠인가요?\n2) 현금영수증 신청 후 이메일은 몇 분 이내에 도착하나요?", "refund", [("faq-refund-001", "unopened-refund"), None]),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = []
    for index, (group, text, category, refs) in enumerate(CASES, 1):
        supported = all(refs)
        rows.append({
            "id": f"p114-dev-{index:03d}", "template_id": f"template-p114-{index:03d}-v1",
            "diagnostic_group": group, "text": text, "split": "dev", "synthetic": True,
            "version": VERSION, "author": "ai-assisted-synthetic-p114",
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
        "version": VERSION, "author": "ai-assisted-synthetic-p114", "synthetic": True,
        "license": "CC0-1.0", "purpose": "development diagnosis only; no promotion holdout",
        "human_gold_review": False, "source": "New AI-authored P11.4 controls; no customer data",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": len(rows), "sha256": hashlib.sha256(dev).hexdigest()},
            "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": hashlib.sha256(b"").hexdigest()},
        },
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
