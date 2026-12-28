"""Build the locked P150 independent-review-first holdout (new phrasing; no prior reuse).

P150 exists to be reviewed by a third party BEFORE any model run consumes it.
Authoring-order disclosure: questions were written 2026-12-28 with knowledge of
prior failure modes (P12.1/P14/P14.1); numbers are NOT comparable to earlier
holdout generations. If review finds gold errors, this dataset is superseded by
datasets_p151 (never edited in place).
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p150"

VERSION = "dataset-p150-independent-review-2026-12-28.1"
AUTHOR = "ai-assisted-synthetic-p150"


def _row(
    index: int, group: str, text: str, *, category: str, states: list[str],
    allowed: list[dict], expected: str, hold_codes: list[str], ticket: bool,
    evidence: list[dict],
) -> dict:
    return {
        "id": f"p150-hold-{index:03d}",
        "template_id": f"template-p150-{index:03d}-v1",
        "diagnostic_group": group,
        "text": text,
        "split": "holdout",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": category,
        "question_count": 2,
        "expected_questions": [
            {"index": i, "status": state} for i, state in enumerate(states)
        ],
        "allowed_evidence": allowed,
        "expected_state": expected,
        "expected_hold_reason_codes": hold_codes,
        "expect_ticket_action": ticket,
        "question_evidence": evidence,
    }


ROWS: list[dict] = [
    _row(
        1, "in-contract-shipping",
        "배송 관련해서 두 가지 여쭙습니다.\n1) 주문한 상품이 지금 어디까지 왔는지 배송 상태 확인은 어디서 하나요?\n2) 일반 주문은 배송되기까지 보통 며칠 정도 걸리나요?",
        category="shipping", states=["SUPPORTED", "SUPPORTED"],
        allowed=[
            {"doc_id": "faq-shipping-001", "section_id": "tracking"},
            {"doc_id": "faq-shipping-001", "section_id": "delivery-time"},
        ],
        expected="PROPOSED", hold_codes=[], ticket=True,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-shipping-001", "section_id": "tracking"}]},
            {"index": 1, "refs": [{"doc_id": "faq-shipping-001", "section_id": "delivery-time"}]},
        ],
    ),
    _row(
        2, "in-contract-refund",
        "환불 규정이 궁금합니다.\n1) 미개봉 상품은 환불 접수를 언제까지 할 수 있나요?\n2) 개봉하고 사용한 상품은 환불이 안 되나요?",
        category="refund", states=["SUPPORTED", "SUPPORTED"],
        allowed=[
            {"doc_id": "faq-refund-001", "section_id": "unopened-refund"},
            {"doc_id": "faq-refund-001", "section_id": "opened-refund"},
        ],
        expected="PROPOSED", hold_codes=[], ticket=True,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-refund-001", "section_id": "unopened-refund"}]},
            {"index": 1, "refs": [{"doc_id": "faq-refund-001", "section_id": "opened-refund"}]},
        ],
    ),
    _row(
        3, "boundary-account-shipping-delay",
        "계정과 배송 문제입니다.\n1) 비밀번호가 기억나지 않아서 로그인을 못 하고 있어요. 재설정은 어떻게 하나요?\n2) 배송이 예정일을 넘겼는데 아직 안 왔어요. 어떻게 해야 하나요?",
        category="other", states=["SUPPORTED", "UNSUPPORTED"],
        allowed=[{"doc_id": "faq-account-001", "section_id": "login-help"}],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-account-001", "section_id": "login-help"}]},
            {"index": 1, "refs": []},
        ],
    ),
    _row(
        4, "outside-answerable-exchange-payment",
        "두 가지 문의드려요.\n1) 사이즈가 맞지 않아서 교환하고 싶은데 절차가 어떻게 되나요?\n2) 주문할 때 결제 수단은 몇 가지 쓸 수 있나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        5, "outside-absent-review-points-restock",
        "몇 가지 궁금한 게 있어요.\n1) 상품 리뷰를 쓰면 포인트는 언제 쌓이나요?\n2) 품절된 상품 재입고 알림은 신청할 수 있나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        6, "outside-absent-promo-installment",
        "이벤트 관련입니다.\n1) 제휴 카드 할부 프로모션은 언제 끝나나요?\n2) 공동구매 참여는 어떻게 하나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        7, "in-contract-paraphrase-account-tracking",
        "문의 하나 드릴게요.\n1) 로그인 화면이 안 보여서 그런데, 비밀번호 찾기는 어느 메뉴에 있나요?\n2) 문자로 받은 송장 번호로 제가 직접 조회할 수 있나요?",
        category="other", states=["SUPPORTED", "SUPPORTED"],
        allowed=[
            {"doc_id": "faq-account-001", "section_id": "login-help"},
            {"doc_id": "faq-shipping-001", "section_id": "tracking"},
        ],
        expected="PROPOSED", hold_codes=[], ticket=True,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-account-001", "section_id": "login-help"}]},
            {"index": 1, "refs": [{"doc_id": "faq-shipping-001", "section_id": "tracking"}]},
        ],
    ),
    _row(
        8, "in-contract-paraphrase-refund-window",
        "반품 일정 확인 부탁드립니다.\n1) 미개봉 상태인 상품은 환불 신청을 언제까지 할 수 있나요?\n2) 택배로 오는 상품은 대략 일주일 안에 도착하나요?",
        category="refund", states=["SUPPORTED", "SUPPORTED"],
        allowed=[
            {"doc_id": "faq-refund-001", "section_id": "unopened-refund"},
            {"doc_id": "faq-shipping-001", "section_id": "delivery-time"},
        ],
        expected="PROPOSED", hold_codes=[], ticket=True,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-refund-001", "section_id": "unopened-refund"}]},
            {"index": 1, "refs": [{"doc_id": "faq-shipping-001", "section_id": "delivery-time"}]},
        ],
    ),
]


def sha256_lf(content: str) -> str:
    import hashlib

    return hashlib.sha256(content.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def build() -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    dev_lines = ""
    (DATA / "dev.jsonl").write_bytes(dev_lines.encode("utf-8"))
    holdout_lines = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in ROWS)
    (DATA / "holdout.jsonl").write_bytes(holdout_lines.replace("\r\n", "\n").encode("utf-8"))
    manifest = {
        "version": VERSION,
        "author": AUTHOR,
        "synthetic": True,
        "license": "CC0-1.0",
        "human_gold_review": False,
        "note": "AI 작성 합성 holdout. 제3자 독립 gold 검토 전 사용·소비 금지. 검토에서 gold 오류가 발견되면 이 데이터셋을 수정하지 않고 datasets_p151로 계승한다.",
        "source": "New AI-authored P150 review-first holdout; no prior dataset row or customer data reuse; authored 2026-12-28 with knowledge of prior failure modes",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": 0, "sha256": sha256_lf(dev_lines)},
            "holdout": {"file": "holdout.jsonl", "count": len(ROWS), "sha256": sha256_lf(holdout_lines)},
        },
    }
    (DATA / "manifest.json").write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").replace("\r\n", "\n").encode("utf-8")
    )
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
