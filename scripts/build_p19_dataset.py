"""Build the preregistered P19 self-authored synthetic diagnostic dataset.

The eight questions were written after examining P14.1 failures and P150.
They are not independent customer samples or an unbiased model benchmark.
No model is called by this script. Never replace a committed P19 dataset in
place after its first model evaluation; use a new generation instead.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "fixtures" / "datasets_p19"
VERSION = "dataset-p19-self-authored-diagnostic-2026-12-29.1"

TRACKING = {"doc_id": "faq-shipping-001", "section_id": "tracking"}
DELIVERY = {"doc_id": "faq-shipping-001", "section_id": "delivery-time"}
UNOPENED = {"doc_id": "faq-refund-001", "section_id": "unopened-refund"}
OPENED = {"doc_id": "faq-refund-001", "section_id": "opened-refund"}
PASSWORD = {"doc_id": "faq-account-001", "section_id": "login-help"}


def row(number: int, group: str, first: str, second: str, *, category: str,
        refs: tuple[dict | None, dict | None]) -> dict:
    supported = [ref is not None for ref in refs]
    state = "PROPOSED" if all(supported) else "HOLD"
    allowed = list(dict.fromkeys((ref["doc_id"], ref["section_id"]) for ref in refs if ref))
    return {
        "id": f"p19-hold-{number:03d}",
        "template_id": f"template-p19-{number:03d}-v1",
        "diagnostic_group": group,
        "text": f"1) {first}\n2) {second}",
        "split": "holdout", "synthetic": True, "version": VERSION,
        "author": "ai-assisted-self-authored-p19", "expected_category": category,
        "question_count": 2,
        "expected_questions": [{"index": i, "status": "SUPPORTED" if yes else "UNSUPPORTED"}
                               for i, yes in enumerate(supported)],
        "allowed_evidence": [{"doc_id": doc, "section_id": section} for doc, section in allowed],
        "expected_state": state,
        "expected_hold_reason_codes": [] if state == "PROPOSED" else ["OUT_OF_EVIDENCE_CONTRACT"],
        "expect_ticket_action": state == "PROPOSED",
        "question_evidence": [{"index": i, "refs": [ref] if ref else []}
                              for i, ref in enumerate(refs)],
    }


ROWS = [
    row(1, "second-action-same-category",
        "주문 내역에서 송장 번호와 배송 상태를 확인하려면 어디를 열어야 하나요?",
        "일반 택배의 배송 기간은 결제 뒤 영업일로 보통 얼마나 걸리나요?",
        category="shipping", refs=(TRACKING, DELIVERY)),
    row(2, "second-action-same-category",
        "미개봉 물품의 환불 요청 기한을 배송 완료일 기준으로 알려주세요.",
        "포장을 개봉해 사용한 물품은 단순 변심 환불이 가능한가요?",
        category="refund", refs=(UNOPENED, OPENED)),
    row(3, "second-action-cross-category",
        "로그인 비밀번호를 잊었을 때 새로 설정할 수 있는 메뉴를 알려주세요.",
        "미개봉 상품은 구매 후 환불 요청이 가능한 기간이 얼마인가요?",
        category="other", refs=(PASSWORD, UNOPENED)),
    row(4, "second-action-cross-category",
        "송장 번호를 볼 수 있는 배송 조회 화면의 위치가 궁금합니다.",
        "개봉한 제품에 불량이 있을 때도 환불 요청이 가능한가요?",
        category="other", refs=(TRACKING, OPENED)),
    row(5, "support-boundary",
        "비밀번호를 분실했는데 로그인 화면에서 어떻게 다시 설정하나요?",
        "현금영수증을 발급받으려면 어떤 메뉴를 이용하나요?",
        category="other", refs=(PASSWORD, None)),
    row(6, "support-boundary",
        "미개봉 상태로 보관한 상품은 환불 신청을 언제까지 하나요?",
        "색상이 다른 제품으로 교환할 때 왕복 운임은 누가 부담하나요?",
        category="other", refs=(UNOPENED, None)),
    row(7, "category-boundary",
        "주문에 쿠폰을 나중에 적용할 수 있는지 안내해 주세요.",
        "신용카드와 계좌이체 외에 이용할 수 있는 결제 수단이 있나요?",
        category="other", refs=(None, None)),
    row(8, "category-boundary",
        "전자제품 품질보증 기간과 적용 기준이 궁금합니다.",
        "발송된 물건의 배송지 주소를 바꾸는 절차를 알려주세요.",
        category="other", refs=(None, None)),
]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_locked(path: Path, data: bytes) -> None:
    if path.exists() and path.read_bytes() != data:
        raise ValueError(f"P19 is locked; refuse to overwrite changed file: {path}")
    path.write_bytes(data)


def build() -> dict:
    DATA.mkdir(parents=True, exist_ok=True)
    dev = b""
    holdout = "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in ROWS).encode("utf-8")
    write_locked(DATA / "dev.jsonl", dev)
    write_locked(DATA / "holdout.jsonl", holdout)
    manifest = {
        "version": VERSION, "author": "ai-assisted-self-authored-p19", "synthetic": True,
        "license": "CC0-1.0", "human_gold_review": False,
        "source": "new synthetic wording written after P14.1 and P150; not independent external data",
        "note": "P19 is an 8-case failure-targeted diagnostic, not a customer success estimate. P150 remains locked.",
        "splits": {
            "dev": {"file": "dev.jsonl", "count": 0, "sha256": sha256(dev)},
            "holdout": {"file": "holdout.jsonl", "count": len(ROWS), "sha256": sha256(holdout)},
        },
    }
    write_locked(DATA / "manifest.json", (json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return manifest


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))
