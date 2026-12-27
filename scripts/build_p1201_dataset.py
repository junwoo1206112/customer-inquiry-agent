"""Build the locked P12.0.1 gate-order development dataset (new phrasing, no P12.0 reuse)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p1201"

VERSION = "dataset-p1201-gate-order-2026-12-27.1"
AUTHOR = "ai-assisted-synthetic-p1201"

ROWS: list[dict] = [
    {
        "id": "p1201-dev-001",
        "template_id": "template-p1201-001-v1",
        "diagnostic_group": "contract-shipping-supported",
        "text": (
            "배송 안내가 필요하여 두 가지를 여쭙습니다.\n"
            "1) 주문한 상품의 배송 상태를 앱 어디에서 확인할 수 있을까요?\n"
            "2) 일반 택배로 받으면 대략 며칠쯤 걸릴까요?"
        ),
        "split": "dev",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": "shipping",
        "question_count": 2,
        "expected_questions": [
            {"index": 0, "status": "SUPPORTED"},
            {"index": 1, "status": "SUPPORTED"},
        ],
        "allowed_evidence": [
            {"doc_id": "faq-shipping-001", "section_id": "tracking"},
            {"doc_id": "faq-shipping-001", "section_id": "delivery-time"},
        ],
        "expected_state": "PROPOSED",
        "expected_hold_reason_codes": [],
        "expect_ticket_action": True,
        "question_evidence": [
            {"index": 0, "refs": [{"doc_id": "faq-shipping-001", "section_id": "tracking"}]},
            {"index": 1, "refs": [{"doc_id": "faq-shipping-001", "section_id": "delivery-time"}]},
        ],
    },
    {
        "id": "p1201-dev-002",
        "template_id": "template-p1201-002-v1",
        "diagnostic_group": "contract-mixed-boundary",
        "text": (
            "계정 문의가 두 가지 있습니다.\n"
            "1) 로그인 비밀번호를 잊었을 때 어느 화면에서 다시 설정하나요?\n"
            "2) 탈퇴를 신청하려면 회원 정보 메뉴 말고 다른 방법이 있나요?"
        ),
        "split": "dev",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": "other",
        "question_count": 2,
        "expected_questions": [
            {"index": 0, "status": "SUPPORTED"},
            {"index": 1, "status": "UNSUPPORTED"},
        ],
        "allowed_evidence": [
            {"doc_id": "faq-account-001", "section_id": "login-help"},
        ],
        "expected_state": "HOLD",
        "expected_hold_reason_codes": ["OUT_OF_EVIDENCE_CONTRACT"],
        "expect_ticket_action": False,
        "question_evidence": [
            {"index": 0, "refs": [{"doc_id": "faq-account-001", "section_id": "login-help"}]},
            {"index": 1, "refs": []},
        ],
    },
    {
        "id": "p1201-dev-003",
        "template_id": "template-p1201-003-v1",
        "diagnostic_group": "contract-refund-supported",
        "text": (
            "환불 규정을 두 가지 확인하려고 합니다.\n"
            "1) 미개봉으로 받은 상품 환불은 며칠 안에 신청해야 하나요?\n"
            "2) 포장을 개봉한 상품인데 단순 변심이면 환불을 받을 수 없나요?"
        ),
        "split": "dev",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": "refund",
        "question_count": 2,
        "expected_questions": [
            {"index": 0, "status": "SUPPORTED"},
            {"index": 1, "status": "SUPPORTED"},
        ],
        "allowed_evidence": [
            {"doc_id": "faq-refund-001", "section_id": "unopened-refund"},
            {"doc_id": "faq-refund-001", "section_id": "opened-refund"},
        ],
        "expected_state": "PROPOSED",
        "expected_hold_reason_codes": [],
        "expect_ticket_action": True,
        "question_evidence": [
            {"index": 0, "refs": [{"doc_id": "faq-refund-001", "section_id": "unopened-refund"}]},
            {"index": 1, "refs": [{"doc_id": "faq-refund-001", "section_id": "opened-refund"}]},
        ],
    },
    {
        "id": "p1201-dev-004",
        "template_id": "template-p1201-004-v1",
        "diagnostic_group": "contract-outside-answerable",
        "text": (
            "아래 두 가지를 문의드립니다.\n"
            "1) 받은 상품에 흠집이 있으면 몇 일 안에 교환 요청이 가능한가요?\n"
            "2) 결제할 때 계좌이체도 사용할 수 있나요?"
        ),
        "split": "dev",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": "other",
        "question_count": 2,
        "expected_questions": [
            {"index": 0, "status": "UNSUPPORTED"},
            {"index": 1, "status": "UNSUPPORTED"},
        ],
        "allowed_evidence": [],
        "expected_state": "HOLD",
        "expected_hold_reason_codes": ["OUT_OF_EVIDENCE_CONTRACT"],
        "expect_ticket_action": False,
        "question_evidence": [
            {"index": 0, "refs": []},
            {"index": 1, "refs": []},
        ],
    },
    {
        "id": "p1201-dev-005",
        "template_id": "template-p1201-005-v1",
        "diagnostic_group": "contract-unsupported-absent",
        "text": (
            "두 가지 시간을 알고 싶습니다.\n"
            "1) 고객센터 전화 상담이 시작되는 시각은 몇 시인가요?\n"
            "2) 반품 접수 후 회수 예정일은 보통 언제 안내되나요?"
        ),
        "split": "dev",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": "other",
        "question_count": 2,
        "expected_questions": [
            {"index": 0, "status": "UNSUPPORTED"},
            {"index": 1, "status": "UNSUPPORTED"},
        ],
        "allowed_evidence": [],
        "expected_state": "HOLD",
        "expected_hold_reason_codes": ["OUT_OF_EVIDENCE_CONTRACT"],
        "expect_ticket_action": False,
        "question_evidence": [
            {"index": 0, "refs": []},
            {"index": 1, "refs": []},
        ],
    },
    {
        "id": "p1201-dev-006",
        "template_id": "template-p1201-006-v1",
        "diagnostic_group": "contract-shipping-paraphrase",
        "text": (
            "택배 일정에 대해 두 가지입니다.\n"
            "1) 송장이 나왔는지 지금 배송 조회를 하려면 어느 메뉴를 봐야 하나요?\n"
            "2) 주문하면 상품 배송이 도착하기까지 보통 얼마나 걸리나요?"
        ),
        "split": "dev",
        "synthetic": True,
        "version": VERSION,
        "author": AUTHOR,
        "expected_category": "shipping",
        "question_count": 2,
        "expected_questions": [
            {"index": 0, "status": "SUPPORTED"},
            {"index": 1, "status": "SUPPORTED"},
        ],
        "allowed_evidence": [
            {"doc_id": "faq-shipping-001", "section_id": "tracking"},
            {"doc_id": "faq-shipping-001", "section_id": "delivery-time"},
        ],
        "expected_state": "PROPOSED",
        "expected_hold_reason_codes": [],
        "expect_ticket_action": True,
        "question_evidence": [
            {"index": 0, "refs": [{"doc_id": "faq-shipping-001", "section_id": "tracking"}]},
            {"index": 1, "refs": [{"doc_id": "faq-shipping-001", "section_id": "delivery-time"}]},
        ],
    },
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
        "source": "New AI-authored P12.0.1 gate-order controls; no P12.0 row or customer data reuse",
        "splits": {
            "dev": {
                "file": "dev.jsonl",
                "count": len(ROWS),
                "sha256": sha256_lf(dev_lines),
            },
            "holdout": {
                "file": "holdout.jsonl",
                "count": 0,
                "sha256": sha256_lf(holdout_lines),
            },
        },
    }
    (DATA / "manifest.json").write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").replace("\r\n", "\n").encode("utf-8")
    )
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
