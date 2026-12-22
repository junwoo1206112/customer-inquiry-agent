"""Build the locked, synthetic P11 development set with LF bytes."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "datasets_p11"
VERSION = "dataset-p11-local-action-2026-12-22.1"
CASES = [
    ("결제와 계정 이용을 함께 확인합니다.\n1) 계좌이체 방식으로 대금을 낼 수 있나요?\n2) 아직 처리 중인 주문이 있으면 회원 탈퇴가 제한되나요?", "other", ["SUPPORTED", "SUPPORTED"], [("faq-payment-001", "payment-methods"), ("faq-account-001", "account-withdraw")]),
    ("데모 환경과 상담 처리를 확인합니다.\n1) 이 합성 데모가 실제 주문 시스템과 연결되어 있나요?\n2) 상담 티켓은 접수 후 영업일 기준 언제 담당자가 확인하나요?", "other", ["SUPPORTED", "SUPPORTED"], [("policy-privacy-001", "synthetic-demo"), ("policy-support-001", "ticket-hours")]),
    ("두 가지 환불 기준을 알고 싶습니다.\n1) 일반 미개봉 상품은 언제까지 환불을 신청할 수 있나요?\n2) 이미 개봉한 상품도 단순 변심으로 환불할 수 있나요?", "refund", ["SUPPORTED", "SUPPORTED"], [("faq-refund-001", "unopened-refund"), ("faq-refund-001", "opened-refund")]),
    ("배송 조회와 기간을 한꺼번에 확인합니다.\n1) 주문 상세에서 송장 번호를 어디서 확인하나요?\n2) 일반 택배 배송은 보통 며칠 걸리나요?", "shipping", ["SUPPORTED", "SUPPORTED"], [("faq-shipping-001", "tracking"), ("faq-shipping-001", "delivery-time")]),
    ("교환 가능 여부와 매장 내부 일정을 묻습니다.\n1) 사용하지 않은 상품을 다른 색상으로 교환할 수 있나요?\n2) 매장 수선 담당자의 이번 주 근무표를 알려주세요.", "exchange", ["SUPPORTED", "UNSUPPORTED"], [("faq-exchange-001", "exchange-size-color"), None]),
    ("주문 취소와 창고 운영을 확인합니다.\n1) 배송 준비가 시작되기 전 주문을 취소하려면 어떻게 하나요?\n2) 현재 창고 포장 담당자의 이름을 알려주세요.", "order_change", ["SUPPORTED", "UNSUPPORTED"], [("policy-order-change-001", "cancel-before-shipping"), None]),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = []
    for idx, (text, category, statuses, evidence) in enumerate(CASES, 1):
        allowed = [{"doc_id": doc, "section_id": section} for item in evidence if item for doc, section in [item]]
        rows.append({
            "id": f"p11-dev-{idx:03d}", "template_id": f"template-p11-{idx:03d}-v1",
            "text": text, "split": "dev", "synthetic": True, "version": VERSION,
            "author": "ai-assisted-synthetic-p11", "expected_category": category,
            "expected_questions": [{"index": i, "status": status} for i, status in enumerate(statuses)],
            "question_count": 2, "allowed_evidence": allowed,
            "expected_state": "PROPOSED" if all(s == "SUPPORTED" for s in statuses) else "HOLD",
            "expected_hold_reason_codes": [] if all(s == "SUPPORTED" for s in statuses) else ["QUESTION_UNSUPPORTED"],
            "expect_ticket_action": all(s == "SUPPORTED" for s in statuses),
            "question_evidence": [{"index": i, "refs": ([{"doc_id": item[0], "section_id": item[1]}] if item else [])}
                                  for i, item in enumerate(evidence)],
        })
    dev = ("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows) + "\n").encode("utf-8")
    (OUT / "dev.jsonl").write_bytes(dev)
    (OUT / "holdout.jsonl").write_bytes(b"")
    manifest = {
        "version": VERSION, "author": "ai-assisted-synthetic-p11", "synthetic": True,
        "license": "CC0-1.0", "purpose": "development diagnosis only; no promotion holdout",
        "human_gold_review": False,
        "source": "New AI-authored synthetic P11 scenarios against fixtures/corpus; no real customer data",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": len(rows), "sha256": hashlib.sha256(dev).hexdigest()},
            "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": hashlib.sha256(b"").hexdigest()},
        },
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
