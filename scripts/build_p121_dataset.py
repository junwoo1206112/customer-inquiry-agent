"""Build the locked P12.1 holdout (new phrasing; no P12.0/P12.0.1 reuse)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p121"

VERSION = "dataset-p121-holdout-2026-12-27.1"
AUTHOR = "ai-assisted-synthetic-p121"


def _row(
    index: int, group: str, text: str, *, category: str, states: list[str],
    allowed: list[dict], expected: str, hold_codes: list[str], ticket: bool,
    evidence: list[dict],
) -> dict:
    return {
        "id": f"p121-hold-{index:03d}",
        "template_id": f"template-p121-{index:03d}-v1",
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
        "배송에 대해 확인할 것이 있습니다.\n1) 지금 주문이 어디까지 왔는지 배송 조회로 볼 수 있는 곳이 어디인가요?\n2) 물건이 배송 완료까지 보통 얼마나 걸리는지 궁금합니다.",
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
        "환불 조건을 확인하려 합니다.\n1) 미개봉 상품의 환불 기간은 며칠인가요?\n2) 개봉해서 사용한 상품도 단순 변심 환불이 됩니까?",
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
        3, "boundary-account",
        "계정 관련해서 두 가지요.\n1) 비밀번호를 잃어버려서 로그인을 못 하고 있습니다. 재설정은 어디서 하나요?\n2) 회원 탈퇴는 진행 중인 주문이 있어도 가능한가요?",
        category="other", states=["SUPPORTED", "UNSUPPORTED"],
        allowed=[{"doc_id": "faq-account-001", "section_id": "login-help"}],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-account-001", "section_id": "login-help"}]},
            {"index": 1, "refs": []},
        ],
    ),
    _row(
        4, "outside-exchange",
        "두 가지 교환 문의입니다.\n1) 색상이 마음에 안 들어 교환하려면 언제까지 가능한가요?\n2) 교환 상품이 불량이면 배송비도 무료인가요?",
        category="exchange", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        5, "outside-absent-benefits",
        "알려주시면 감사하겠습니다.\n1) 이벤트 당첨 상품은 발송이 언제 시작되나요?\n2) 리뷰 작성 포인트는 언제 지급되나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        6, "outside-absent-hours",
        "시간 관련해서 두 가지입니다.\n1) 야간 배송은 몇 시까지 신청할 수 있나요?\n2) 휴일에도 고객센터 상담 전화를 받나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        7, "in-contract-paraphrase-shipping",
        "택배 물건이 두 개 있는데요.\n1) 송장 번호로 지금 어디쯤 오고 있는지 조회하는 방법을 알려주세요.\n2) 하자 없는 상품 배송은 보통 며칠쯤 걸리나요?",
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
        8, "in-contract-paraphrase-refund",
        "반품과 환불에 대해 확인 부탁드립니다.\n1) 미개봉인 상품은 환불 접수를 며칠 안에 해야 하나요?\n2) 포장을 개봉한 경우라면 환불이 안 되는 건가요?",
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
        "note": "AI 작성 합성 holdout. 실제 고객 자료 아님. 계약 내/밖 gold와 결정론 판정을 사전 검증.",
        "source": "New AI-authored P12.1 holdout controls; no P12.0/P12.0.1 row or customer data reuse",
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
