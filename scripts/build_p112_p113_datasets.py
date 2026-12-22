"""Generate the two independent, synthetic P11.2/P11.3 development datasets."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# (inquiry, category, expected section for each question; None means no answer).
CASES = {
    "p112": [
        ("회원 계정과 결제 메뉴를 확인합니다.\n1) 아직 처리 중인 주문이 있을 때 회원 탈퇴가 허용되나요?\n2) 현금영수증은 어느 메뉴에서 신청할 수 있나요?", "other", [("faq-account-001", "account-withdraw"), ("faq-payment-001", "receipt")]),
        ("발송 후 주소와 지연 절차를 확인합니다.\n1) 상품 발송이 끝난 다음 주소를 바꿀 수 있나요?\n2) 배송 예정일이 지나고 3영업일 동안 상태가 그대로면 어떤 절차를 밟나요?", "shipping", [("policy-shipping-002", "address-change-after"), ("faq-shipping-001", "delay")]),
        ("주소 변경과 도서산간 기간을 묻습니다.\n1) 이미 발송된 택배의 수령 주소를 수정할 수 있나요?\n2) 도서산간 지역 배송 기간은 일반 배송보다 얼마나 더 걸리나요?", "shipping", [("policy-shipping-002", "address-change-after"), ("faq-shipping-001", "delivery-time")]),
        ("색상 교환의 비용과 화면 표시를 확인합니다.\n1) 사용하지 않은 상품의 색상 교환 배송비는 어떻게 되나요?\n2) 불량 교환 사진 첨부 버튼은 어떤 색으로 표시되나요?", "exchange", [("faq-exchange-001", "exchange-size-color"), None]),
        ("계정 재설정과 결제 화면 표시를 묻습니다.\n1) 로그인 비밀번호를 잊으면 어느 메뉴에서 다시 설정하나요?\n2) 결제 화면의 글자 크기는 몇 단계로 바꿀 수 있나요?", "other", [("faq-account-001", "login-help"), None]),
    ],
    "p113": [
        ("불량 교환과 재고 화면 표시를 확인합니다.\n1) 불량 상품은 수령일부터 며칠 이내 무상 교환을 요청할 수 있나요?\n2) 상품 재고 화면의 글자 크기는 몇 단계로 조절할 수 있나요?", "exchange", [("faq-exchange-001", "exchange-defective"), None]),
        ("계정 재설정과 배송 화면 표시를 묻습니다.\n1) 비밀번호를 잊었을 때 어떤 메뉴에서 재설정하나요?\n2) 배송 조회 아이콘은 어떤 모양인가요?", "other", [("faq-account-001", "login-help"), None]),
        ("지연 대응과 재고 화면 표시를 묻습니다.\n1) 배송이 지연되어 3영업일 동안 상태 변화가 없을 때 어디에 문의하나요?\n2) 재고 화면 글자 크기는 몇 단계인가요?", "shipping", [("faq-shipping-001", "delay"), None]),
        ("색상 교환과 교환 화면 표시를 묻습니다.\n1) 사용하지 않은 상품의 색상 교환은 언제까지 신청하나요?\n2) 불량 교환 사진 첨부 버튼은 어떤 색인가요?", "exchange", [("faq-exchange-001", "exchange-size-color"), None]),
        ("배송 기간과 배송 화면 표시를 묻습니다.\n1) 일반 택배는 결제 완료 후 보통 언제 도착하나요?\n2) 배송 조회 아이콘은 어떤 모양인가요?", "shipping", [("faq-shipping-001", "delivery-time"), None]),
        ("결제 안내의 두 항목을 확인합니다.\n1) 계좌이체로 결제할 수 있나요?\n2) 현금영수증은 어디에서 신청하나요?", "other", [("faq-payment-001", "payment-methods"), ("faq-payment-001", "receipt")]),
    ],
}


def main() -> None:
    for phase, cases in CASES.items():
        out = ROOT / "fixtures" / f"datasets_{phase}"
        out.mkdir(exist_ok=True)
        version = f"dataset-{phase}-isolated-dev-2026-12-22.{2 if phase == 'p113' else 1}"
        rows = []
        for i, (text, category, refs) in enumerate(cases, 1):
            supported = all(refs)
            rows.append({
                "id": f"{phase}-dev-{i:03d}", "template_id": f"template-{phase}-{i:03d}-v1",
                "text": text, "split": "dev", "synthetic": True, "version": version,
                "author": f"ai-assisted-synthetic-{phase}", "expected_category": category,
                "question_count": 2,
                "expected_questions": [{"index": j, "status": "SUPPORTED" if ref else "UNSUPPORTED"}
                                       for j, ref in enumerate(refs)],
                "allowed_evidence": [{"doc_id": ref[0], "section_id": ref[1]} for ref in refs if ref],
                "expected_state": "PROPOSED" if supported else "HOLD",
                "expected_hold_reason_codes": [] if supported else ["QUESTION_UNSUPPORTED"],
                "expect_ticket_action": bool(supported),
                "question_evidence": [{"index": j, "refs": [{"doc_id": ref[0], "section_id": ref[1]}] if ref else []}
                                      for j, ref in enumerate(refs)],
            })
        dev = ("\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in rows) + "\n").encode()
        (out / "dev.jsonl").write_bytes(dev)
        (out / "holdout.jsonl").write_bytes(b"")
        manifest = {"version": version, "author": f"ai-assisted-synthetic-{phase}",
                    "synthetic": True, "license": "CC0-1.0",
                    "purpose": "development diagnosis only; no promotion holdout", "human_gold_review": False,
                    "source": f"New AI-authored {phase} synthetic controls; no customer data",
                    "splits": {"dev": {"file": "dev.jsonl", "count": len(rows), "sha256": hashlib.sha256(dev).hexdigest()},
                               "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": hashlib.sha256(b"").hexdigest()}}}
        (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
