"""Create the preregistered, development-only P8.2 synthetic dataset."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.evaluate import validate_dataset  # noqa: E402

VERSION = "dataset-p82-diagnostic-2026-12-21.1"
SOURCE = ROOT / "fixtures" / "datasets_p8"
TARGET = ROOT / "fixtures" / "datasets_p82"


def ref(doc_id: str, section_id: str) -> dict[str, str]:
    return {"doc_id": doc_id, "section_id": section_id}


def new_row(case_id: str, text: str, category: str, refs: list[dict[str, str]]) -> dict:
    return {
        "allowed_evidence": refs,
        "author": "ai-assisted-synthetic-p82",
        "expect_ticket_action": True,
        "expected_category": category,
        "expected_hold_reason_codes": [],
        "expected_questions": [{"index": index, "status": "SUPPORTED"} for index in range(2)],
        "expected_state": "PROPOSED",
        "id": case_id,
        "question_count": 2,
        "question_evidence": [{"index": index, "refs": [item]} for index, item in enumerate(refs)],
        "split": "dev",
        "synthetic": True,
        "template_id": f"template-{case_id}-v1",
        "text": text,
        "version": VERSION,
    }


def main() -> None:
    original = [json.loads(line) for line in (SOURCE / "dev.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [{**row, "version": VERSION} for row in original]
    rows += [
        new_row(
            "dev-023",
            "일반 택배는 결제 뒤 보통 며칠 안에 도착하나요? 배송 예정일이 지나고 상태가 계속 그대로라면 어디에 문의하나요?",
            "shipping",
            [ref("faq-shipping-001", "delivery-time"), ref("faq-shipping-001", "delay")],
        ),
        new_row(
            "dev-024",
            "미사용 상품의 색상 교환은 수령 후 언제까지 신청할 수 있나요? 오배송된 물건도 무상 교환을 요청할 수 있나요?",
            "exchange",
            [ref("faq-exchange-001", "exchange-size-color"), ref("faq-exchange-001", "exchange-defective")],
        ),
    ]
    TARGET.mkdir(exist_ok=True)
    dev_bytes = ("\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + "\n").encode("utf-8")
    (TARGET / "dev.jsonl").write_bytes(dev_bytes)
    (TARGET / "holdout.jsonl").write_bytes(b"")
    manifest = {
        "version": VERSION,
        "author": "ai-assisted-synthetic-p82",
        "synthetic": True,
        "purpose": "development diagnosis only; no promotion holdout",
        "human_gold_review": False,
        "provenance": {row["id"]: "fixtures/datasets_p8/dev.jsonl; unchanged text and gold" for row in original}
        | {case_id: "new AI-authored synthetic two-question development case" for case_id in ("dev-023", "dev-024")},
        "splits": {
            "dev": {"file": "dev.jsonl", "count": 5, "sha256": hashlib.sha256(dev_bytes).hexdigest()},
            "holdout": {"file": "holdout.jsonl", "count": 0, "sha256": hashlib.sha256(b"").hexdigest()},
        },
    }
    (TARGET / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(validate_dataset(TARGET), ensure_ascii=False))


if __name__ == "__main__":
    main()
