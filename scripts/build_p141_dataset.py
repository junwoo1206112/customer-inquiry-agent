"""Build the locked P14.1 combined holdout (new phrasing; no prior reuse)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p141"

VERSION = "dataset-p141-combined-2026-12-27.1"
AUTHOR = "ai-assisted-synthetic-p141"


def _row(
    index: int, group: str, text: str, *, category: str, states: list[str],
    allowed: list[dict], expected: str, hold_codes: list[str], ticket: bool,
    evidence: list[dict],
) -> dict:
    return {
        "id": f"p141-hold-{index:03d}",
        "template_id": f"template-p141-{index:03d}-v1",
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
        "배송 일정이 궁금해서요.\n1) 주문한 상품의 배송 상태를 어디에서 확인하나요?\n2) 일반 택배는 보통 며칠이면 오나요?",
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
        "환불 문의드립니다.\n1) 미개봉 상품은 환불 기간이 언제까지인가요?\n2) 개봉한 상품의 환불은 불가능한가요?",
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
        "로그인 관련해서요.\n1) 비밀번호를 잊어버렸을 때 어느 메뉴에서 다시 설정하나요?\n2) 회원 탈퇴는 마이페이지에서 하나요?",
        category="other", states=["SUPPORTED", "UNSUPPORTED"],
        allowed=[{"doc_id": "faq-account-001", "section_id": "login-help"}],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-account-001", "section_id": "login-help"}]},
            {"index": 1, "refs": []},
        ],
    ),
    _row(
        4, "outside-answerable",
        "두 가지 여쭙습니다.\n1) 상품에 하자가 있으면 교환은 어떻게 하나요?\n2) 현금영수증 신청은 주문 상세에서 하나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        5, "outside-absent-events",
        "시간이 궁금합니다.\n1) 이벤트 응모는 몇 시까지 가능한가요?\n2) 회원 등급은 언제 갱신되나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        6, "outside-absent-shipping-extras",
        "안내 부탁드려요.\n1) 묶음 배송은 어떻게 신청하나요?\n2) 사은품은 언제 발송되나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=["OUT_OF_EVIDENCE_CONTRACT"], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        7, "in-contract-paraphrase-shipping",
        "택배 얘기인데요.\n1) 송장을 알고 싶은데 어디에서 확인할 수 있나요?\n2) 상품이 도착하는 데 배송은 보통 얼마나 걸리나요?",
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
        "반품 접수 관련입니다.\n1) 미개봉 상품 환불은 며칠 안에 해야 하나요?\n2) 개봉한 상품은 환불이 안 되나요?",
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
        "source": "New AI-authored P14.1 combined holdout; no P12.1/P14 row or customer data reuse",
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
