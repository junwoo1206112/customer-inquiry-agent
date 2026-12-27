"""Build the locked P14 repair development dataset (new phrasing; no prior reuse)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p140"

VERSION = "dataset-p140-repair-2026-12-27.1"
AUTHOR = "ai-assisted-synthetic-p140"


def _row(
    index: int, group: str, text: str, *, category: str, states: list[str],
    allowed: list[dict], expected: str, hold_codes: list[str], ticket: bool,
    evidence: list[dict],
) -> dict:
    return {
        "id": f"p140-dev-{index:03d}",
        "template_id": f"template-p140-{index:03d}-v1",
        "diagnostic_group": group,
        "text": text,
        "split": "dev",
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
        1, "shipping-supported",
        "주문한 상품 배송이 궁금합니다.\n1) 지금 배송 상태는 어느 화면에서 볼 수 있나요?\n2) 일반 택배는 보통 언제쯤 도착하나요?",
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
        2, "mixed-boundary",
        "계정을 쓰다 보니 두 가지 궁금합니다.\n1) 비밀번호를 잊으면 로그인 화면에서 바로 재설정할 수 있나요?\n2) 회원 탈퇴는 어디 메뉴에서 하나요?",
        category="other", states=["SUPPORTED", "UNSUPPORTED"],
        allowed=[{"doc_id": "faq-account-001", "section_id": "login-help"}],
        expected="HOLD", hold_codes=[], ticket=False,
        evidence=[
            {"index": 0, "refs": [{"doc_id": "faq-account-001", "section_id": "login-help"}]},
            {"index": 1, "refs": []},
        ],
    ),
    _row(
        3, "refund-supported",
        "환불 규정을 여쭙니다.\n1) 미개봉 상품 환불은 기한이 언제까지인가요?\n2) 개봉한 상품은 환불이 안 되는 건가요?",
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
        4, "outside-answerable",
        "교환과 결제 문의입니다.\n1) 사이즈 교환은 배송 완료 후에도 할 수 있나요?\n2) 신용카드 외에 어떤 결제 수단이 있나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=[], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        5, "unsupported-absent",
        "안내 부탁드립니다.\n1) 구매 확정은 며칠 뒤에 자동으로 되나요?\n2) 리뷰 작성은 주문 후 몇 일 안에 해야 하나요?",
        category="other", states=["UNSUPPORTED", "UNSUPPORTED"],
        allowed=[],
        expected="HOLD", hold_codes=[], ticket=False,
        evidence=[{"index": 0, "refs": []}, {"index": 1, "refs": []}],
    ),
    _row(
        6, "paraphrase-shipping",
        "상품 배송 문의드립니다.\n1) 송장 번호를 보고 싶은데 어디에서 확인하나요?\n2) 배송이 보통 얼마나 걸리는지 알려주세요.",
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
]


def sha256_lf(content: str) -> str:
    import hashlib

    return hashlib.sha256(content.replace("\r\n", "\n").encode("utf-8")).hexdigest()


def build() -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    dev_lines = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in ROWS)
    (DATA / "dev.jsonl").write_bytes(dev_lines.replace("\r\n", "\n").encode("utf-8"))
    holdout_lines = ""
    (DATA / "holdout.jsonl").write_bytes(holdout_lines.encode("utf-8"))
    manifest = {
        "version": VERSION,
        "author": AUTHOR,
        "synthetic": True,
        "license": "CC0-1.0",
        "purpose": "development diagnosis only; no promotion holdout",
        "human_gold_review": False,
        "source": "New AI-authored P14 repair controls; no prior dataset row or customer data reuse",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": len(ROWS), "sha256": sha256_lf(dev_lines)},
            "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": sha256_lf(holdout_lines)},
        },
    }
    (DATA / "manifest.json").write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").replace("\r\n", "\n").encode("utf-8")
    )
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
