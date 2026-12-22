"""Generate locked LF-only P11.1 synthetic development controls."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "fixtures" / "datasets_p111"
VERSION = "dataset-p111-mixed-failures-2026-12-22.1"

# Text and gold are authored before model calls. None means no corpus answer.
CASES = [
    ("지원-부정-계정", "회원 서비스의 제한을 함께 확인합니다.\n1) 처리 중인 주문을 남긴 채 회원 탈퇴를 진행할 수 있나요?\n2) 상담 기록 티켓만 만들면 환불이 바로 실행되나요?", "other", [("faq-account-001", "account-withdraw"), ("policy-support-001", "ticket-scope")]),
    ("지원-혼합-결제", "신청 메뉴와 정보 제출 조건을 묻습니다.\n1) 결제를 마친 뒤 세금계산서를 신청하는 메뉴는 어디인가요?\n2) 상담을 받으려면 신용카드 번호를 제공해야 하나요?", "other", [("faq-payment-001", "receipt"), ("policy-privacy-001", "no-pii")]),
    ("지원-부정-배송지", "배송지 변경 시점을 확인합니다.\n1) 결제 뒤 배송 준비 전에는 주소를 수정할 수 있나요?\n2) 상품이 이미 발송된 뒤 배송지 변경을 요청할 수 있나요?", "shipping", [("policy-shipping-002", "address-change-before"), ("policy-shipping-002", "address-change-after")]),
    ("지원-긍정-배송지", "배송 정보 두 곳을 확인합니다.\n1) 결제 직후 배송 준비 전 주소 변경을 요청하는 위치는 어디인가요?\n2) 주문 상세의 배송 조회에서 송장 번호를 볼 수 있나요?", "shipping", [("policy-shipping-002", "address-change-before"), ("faq-shipping-001", "tracking")]),
    ("미지원-교환-내부시설", "교환 조건과 창고 내부 정보를 확인합니다.\n1) 배송 완료 뒤 미사용 상품의 색상 교환 기한은 며칠인가요?\n2) 교환품을 보관하는 오프라인 창고는 건물 몇 층에 있나요?", "exchange", [("faq-exchange-001", "exchange-size-color"), None]),
    ("미지원-계정-담당자", "계정 메뉴와 상담 담당자 정보를 확인합니다.\n1) 로그인 비밀번호를 잊었을 때 재설정 메뉴를 사용할 수 있나요?\n2) 상담 담당자의 직통 전화번호는 무엇인가요?", "other", [("faq-account-001", "login-help"), None]),
    ("미지원-배송-동일범주", "일반 배송 기간과 화면 설정을 묻습니다.\n1) 일반 택배는 결제 완료 뒤 영업일 기준 언제 도착하나요?\n2) 배송 조회 메뉴의 글자 크기는 몇 단계로 조절하나요?", "shipping", [("faq-shipping-001", "delivery-time"), None]),
    ("미지원-배송-교차범주", "일반 배송 기간과 다른 화면 설정을 묻습니다.\n1) 일반 택배는 결제 완료 뒤 영업일 기준 언제 도착하나요?\n2) 상품 재고 화면의 글자 크기는 몇 단계로 조절하나요?", "shipping", [("faq-shipping-001", "delivery-time"), None]),
]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    rows = []
    for index, (group, text, category, refs) in enumerate(CASES, 1):
        support = [ref is not None for ref in refs]
        rows.append({
            "id": f"p111-dev-{index:03d}", "template_id": f"template-p111-{index:03d}-v1",
            "diagnostic_group": group, "text": text, "split": "dev", "synthetic": True,
            "version": VERSION, "author": "ai-assisted-synthetic-p111",
            "expected_category": category, "question_count": 2,
            "expected_questions": [{"index": i, "status": "SUPPORTED" if is_supported else "UNSUPPORTED"}
                                   for i, is_supported in enumerate(support)],
            "allowed_evidence": [{"doc_id": doc, "section_id": section}
                                 for ref in refs if ref for doc, section in [ref]],
            "expected_state": "PROPOSED" if all(support) else "HOLD",
            "expected_hold_reason_codes": [] if all(support) else ["QUESTION_UNSUPPORTED"],
            "expect_ticket_action": all(support),
            "question_evidence": [{"index": i, "refs": ([{"doc_id": ref[0], "section_id": ref[1]}]
                                                 if ref else [])} for i, ref in enumerate(refs)],
        })
    dev = ("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows) + "\n").encode("utf-8")
    (OUT / "dev.jsonl").write_bytes(dev)
    (OUT / "holdout.jsonl").write_bytes(b"")
    manifest = {
        "version": VERSION, "author": "ai-assisted-synthetic-p111", "synthetic": True,
        "license": "CC0-1.0", "purpose": "development diagnosis only; no promotion holdout",
        "human_gold_review": False, "source": "New AI-authored P11.1 synthetic control scenarios; no customer data",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": len(rows), "sha256": hashlib.sha256(dev).hexdigest()},
            "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": hashlib.sha256(b"").hexdigest()},
        },
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
