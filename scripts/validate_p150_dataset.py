"""Validate the locked P150 review-first holdout, gold, contract verdicts, and overlap.

P150 is locked for third-party gold review. It must not be consumed by a model
run before evidence/independent-review-<date>.md records the review outcome.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import _lexical_similarity, validate_dataset  # noqa: E402
from app.evidence_contract import load_evidence_contract  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402

DATA = ROOT / "fixtures" / "datasets_p150"
CONTRACT = ROOT / "fixtures" / "evidence_contract.json"

EXPECTED_IN_CONTRACT: dict[str, list[int]] = {
    "p150-hold-001": [0, 1],
    "p150-hold-002": [0, 1],
    "p150-hold-003": [0],
    "p150-hold-004": [],
    "p150-hold-005": [],
    "p150-hold-006": [],
    "p150-hold-007": [0, 1],
    "p150-hold-008": [0, 1],
}
EXPECTED_OUT_CONTRACT: dict[str, list[int]] = {
    "p150-hold-003": [1],
    "p150-hold-004": [0, 1],
    "p150-hold-005": [0, 1],
    "p150-hold-006": [0, 1],
}


def _text(row: dict) -> str:
    return str(row.get("text") or row.get("question") or "")


def validate() -> dict:
    lock = validate_dataset(DATA)
    if (lock["dev_count"], lock["holdout_count"]) != (0, 8):
        raise ValueError("P150 requires an empty dev split and exactly eight holdout rows")
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    contract = load_evidence_contract(CONTRACT, corpus)
    rows = [json.loads(line) for line in (DATA / "holdout.jsonl").read_text(encoding="utf-8").splitlines()]
    if [row["id"] for row in rows] != [f"p150-hold-{i:03d}" for i in range(1, 9)]:
        raise ValueError("P150 case IDs changed")
    if sum(row["expected_state"] == "PROPOSED" for row in rows) != 4:
        raise ValueError("P150 PROPOSED/HOLD balance changed")

    verdicts: dict[str, list[int]] = {}
    supported_top1 = 0
    for row in rows:
        questions = split_questions(row["text"])
        if len(questions) != 2 or row["question_count"] != 2:
            raise ValueError(f"{row['id']}: segmentation changed")
        snapshot, strategy = select_retrieval_hits(corpus, row["text"], questions, focused=True, top_k=3)
        if strategy != "question-top1-v1" or len(snapshot) != 2:
            raise ValueError(f"{row['id']}: focused retrieval hit collision")
        top1 = [corpus.search(question, top_k=1)[0] for question in questions]
        if (top1[0].doc_id, top1[0].section_id) == (top1[1].doc_id, top1[1].section_id):
            raise ValueError(f"{row['id']}: top-one sections must be distinct")
        in_contract: list[int] = []
        for index, (question, gold, hit) in enumerate(zip(questions, row["question_evidence"], top1, strict=True)):
            status = row["expected_questions"][index]["status"]
            if gold["index"] != index or row["expected_questions"][index]["index"] != index:
                raise ValueError(f"{row['id']}: gold index changed")
            matched = contract.match_question(question)
            if matched:
                in_contract.append(index)
            if status == "SUPPORTED":
                if gold["refs"] != [{"doc_id": hit.doc_id, "section_id": hit.section_id}]:
                    raise ValueError(f"{row['id']}: supported top1 not gold")
                allowed = contract.allowed_sections_for(matched)
                if (hit.doc_id, hit.section_id) not in allowed:
                    raise ValueError(f"{row['id']}: supported gold top1 outside the contract binding")
                section = corpus.get_section(hit.doc_id, hit.section_id)
                if hit.quote != section.text:
                    raise ValueError(f"{row['id']}: top-one quote is not the full gold section")
                supported_top1 += 1
            elif status != "UNSUPPORTED" or gold["refs"]:
                raise ValueError(f"{row['id']}: unsupported gold invalid")
        verdicts[row["id"]] = in_contract
    if verdicts != EXPECTED_IN_CONTRACT:
        raise ValueError(f"P150 deterministic contract verdicts changed: {verdicts}")
    for case_id, out_indexes in EXPECTED_OUT_CONTRACT.items():
        row = next(item for item in rows if item["id"] == case_id)
        questions = split_questions(row["text"])
        for index in out_indexes:
            if contract.match_question(questions[index]):
                raise ValueError(f"{case_id}: question {index} must stay out of contract")

    history = [(path, json.loads(line)) for path in (ROOT / "fixtures").glob("datasets*/**/*.jsonl")
               if "datasets_p150" not in str(path)
               for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for field in ("id", "template_id"):
        if {row[field] for row in rows} & {item.get(field) for _, item in history}:
            raise ValueError(f"P150 historical {field} overlap")
    def normalized(value: dict) -> str:
        return " ".join(_text(value).split())
    if {normalized(row) for row in rows} & {normalized(item) for _, item in history}:
        raise ValueError("P150 historical text overlap")
    best = max((_lexical_similarity(row["text"], _text(item)), row["id"], item.get("id"),
                str(path.relative_to(ROOT))) for row in rows for path, item in history)
    within = max((_lexical_similarity(left["text"], right["text"]), left["id"], right["id"])
                 for i, left in enumerate(rows) for right in rows[i + 1:])
    new_questions = [(row["id"], question) for row in rows for question in split_questions(row["text"])]
    old_questions = [(path, item.get("id"), question) for path, item in history
                     for question in split_questions(_text(item))]
    if {question for _, question in new_questions} & {question for _, _, question in old_questions}:
        raise ValueError("P150 historical exact question overlap")
    question_best = max((_lexical_similarity(question, old), cid, old_id, str(path.relative_to(ROOT)))
                        for cid, question in new_questions for path, old_id, old in old_questions)
    # A preparation packet is not a completed human review. These paths are
    # candidates only; evaluation must verify a signed-off outcome separately.
    review_records = sorted(
        path for path in (ROOT / "evidence").glob("independent-review-*.md")
        if re.fullmatch(r"independent-review-\d{8}\.md", path.name)
    )
    return {
        "dataset_sha256": lock["manifest"]["splits"]["holdout"]["sha256"],
        "historical_rows": len(history),
        "supported_top1": supported_top1,
        "deterministic_contract_verdicts": verdicts,
        "evidence_contract_fingerprint": contract.fingerprint,
        "evidence_contract_version": contract.version,
        "corpus_fingerprint": corpus.fingerprint,
        "max_historical_similarity": best,
        "max_internal_similarity": within,
        "max_historical_question_similarity": question_best,
        "independent_review_record_candidates": [record.name for record in review_records],
        "consumption_gate": "model runs on datasets_p150 require a completed independent review record; on gold errors supersede with datasets_p151, never edit in place",
        "policy_note": "contract and gold are AI-authored synthetic drafts; human policy approval is on file (owner-approved-2026-12-27) but independent gold review is pending",
    }


if __name__ == "__main__":
    print(json.dumps(validate(), ensure_ascii=False, indent=2))
