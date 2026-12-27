"""Build the locked P12.0 restricted-evidence-contract development dataset."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p120"

VERSION = "dataset-p120-restricted-evidence-2026-12-27.1"
AUTHOR = "ai-assisted-synthetic-p120"

ROWS: list[dict] = [
    {
        "id": "p120-dev-001",
        "template_id": "template-p120-001-v1",
        "diagnostic_group": "contract-shipping-supported",
        "text": (
            "배송과 관련해 두 가지 여쭙습니다.\n"
            "1) 주문한 상품의 배송 상태를 어디에서 확인할 수 있나요?\n"
            "2) 일반 택배는 보통 며칠 안에 도착하나요?"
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
        "id": "p120-dev-002",
        "template_id": "template-p120-002-v1",
        "diagnostic_group": "contract-mixed-boundary",
        "text": (
            "계정 이용과 관련해 두 가지 문의드립니다.\n"
            "1) 비밀번호를 잊어버렸을 때 어느 메뉴에서 다시 설정할 수 있나요?\n"
            "2) 회원 탈퇴는 마이페이지 어디에서 진행할 수 있나요?"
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
        "id": "p120-dev-003",
        "template_id": "template-p120-003-v1",
        "diagnostic_group": "contract-refund-supported",
        "text": (
            "환불 기준에 대해 두 가지 확인 부탁드립니다.\n"
            "1) 미개봉 상품은 환불을 언제까지 요청할 수 있나요?\n"
            "2) 개봉한 상품인데 단순 변심이라면 환불이 가능한가요?"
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
        "id": "p120-dev-004",
        "template_id": "template-p120-004-v1",
        "diagnostic_group": "contract-outside-answerable",
        "text": (
            "주문과 관련해 두 가지 궁금합니다.\n"
            "1) 사이즈가 맞지 않으면 교환은 어떻게 신청하나요?\n"
            "2) 가상계좌로 결제하면 입금 확인은 얼마나 걸리나요?"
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
        "id": "p120-dev-005",
        "template_id": "template-p120-005-v1",
        "diagnostic_group": "contract-unsupported-absent",
        "text": (
            "두 가지 시점을 확인하고 싶습니다.\n"
            "1) 결제 승인 문자는 몇 시에 발송되나요?\n"
            "2) 창고의 주문 마감 시각은 언제인가요?"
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
        "id": "p120-dev-006",
        "template_id": "template-p120-006-v1",
        "diagnostic_group": "contract-shipping-paraphrase",
        "text": (
            "택배 배송에 대해 궁금한 점이 있습니다.\n"
            "1) 송장 번호와 지금 배송이 어느 정도 진행됐는지 사이트 어디에서 볼 수 있을까요?\n"
            "2) 주문하고 나면 상품 배송은 보통 몇 일 뒤에 오나요?"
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
        "source": "New AI-authored P12.0 contract-scope controls; no customer data",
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
