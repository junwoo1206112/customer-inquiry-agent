"""Validate P19's frozen synthetic gold, contract, evidence and prior overlap.

This is deterministic data validation, not a model evaluation. P150 remains
unconsumed and locked under its independent-human-review protocol.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import _lexical_similarity, validate_dataset  # noqa: E402
from app.evidence_contract import load_evidence_contract  # noqa: E402
from app.text import normalize_text, split_questions  # noqa: E402

DATA = ROOT / "fixtures" / "datasets_p19"
MAX_PRIOR_SIMILARITY = 0.5


def _text(row: dict) -> str:
    return str(row.get("text") or row.get("question") or "")


def validate() -> dict:
    lock = validate_dataset(DATA)
    if (lock["dev_count"], lock["holdout_count"]) != (0, 8):
        raise ValueError("P19 requires 0 development and 8 holdout cases")
    rows = [json.loads(line) for line in (DATA / "holdout.jsonl").read_text(encoding="utf-8").splitlines()]
    if [row["id"] for row in rows] != [f"p19-hold-{index:03d}" for index in range(1, 9)]:
        raise ValueError("P19 IDs changed")
    if sum(row["expected_state"] == "PROPOSED" for row in rows) != 4:
        raise ValueError("P19 proposed/hold balance changed")
    groups: dict[str, int] = {}
    corpus = load_corpus(ROOT / "fixtures" / "corpus")
    contract = load_evidence_contract(ROOT / "fixtures" / "evidence_contract.json", corpus)
    supported_top1 = 0
    for row in rows:
        groups[row["diagnostic_group"]] = groups.get(row["diagnostic_group"], 0) + 1
        questions = split_questions(row["text"])
        if len(questions) != 2 or row["question_count"] != 2:
            raise ValueError(f"{row['id']}: not two questions")
        gold_support = []
        for index, question in enumerate(questions):
            expected = row["expected_questions"][index]
            refs = row["question_evidence"][index]["refs"]
            if expected["index"] != index or row["question_evidence"][index]["index"] != index:
                raise ValueError(f"{row['id']}: wrong gold index")
            match = contract.match_question(question)
            is_supported = bool(match)
            gold_support.append(is_supported)
            if (expected["status"] == "SUPPORTED") != is_supported:
                raise ValueError(f"{row['id']}: contract/gold mismatch at question {index}")
            if is_supported:
                if len(refs) != 1:
                    raise ValueError(f"{row['id']}: missing or multiple gold refs")
                gold = (refs[0]["doc_id"], refs[0]["section_id"])
                if gold not in contract.allowed_sections_for(match):
                    raise ValueError(f"{row['id']}: gold outside contract")
                hit = corpus.search(question, top_k=1)[0]
                if (hit.doc_id, hit.section_id) != gold:
                    raise ValueError(f"{row['id']}: supported gold not top1")
                supported_top1 += 1
            elif refs:
                raise ValueError(f"{row['id']}: unsupported question has gold refs")
        state = "PROPOSED" if all(gold_support) else "HOLD"
        expected_allowed = {tuple(ref.items()) for item in row["question_evidence"] for ref in item["refs"]}
        actual_allowed = {tuple(ref.items()) for ref in row["allowed_evidence"]}
        if expected_allowed != actual_allowed:
            raise ValueError(f"{row['id']}: allowed evidence differs from gold refs")
        if row["expected_state"] != state or row["expect_ticket_action"] != (state == "PROPOSED"):
            raise ValueError(f"{row['id']}: state/action gold mismatch")
        if row["expected_hold_reason_codes"] != ([] if state == "PROPOSED" else ["OUT_OF_EVIDENCE_CONTRACT"]):
            raise ValueError(f"{row['id']}: HOLD reason gold mismatch")
    if groups != {"second-action-same-category": 2, "second-action-cross-category": 2,
                  "support-boundary": 2, "category-boundary": 2}:
        raise ValueError(f"P19 diagnostic strata changed: {groups}")

    history = [(path, json.loads(line)) for path in (ROOT / "fixtures").glob("datasets*/**/*.jsonl")
               if "datasets_p19" not in str(path)
               for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    for field in ("id", "template_id"):
        if {row[field] for row in rows} & {old.get(field) for _, old in history}:
            raise ValueError(f"P19 prior {field} overlap")
    new_text = {normalize_text(_text(row)) for row in rows}
    old_text = {normalize_text(_text(row)) for _, row in history}
    if new_text & old_text:
        raise ValueError("P19 prior full-text overlap")
    new_questions = {normalize_text(q) for row in rows for q in split_questions(row["text"])}
    old_questions = {normalize_text(q) for _, row in history for q in split_questions(_text(row))}
    if new_questions & old_questions:
        raise ValueError("P19 prior exact-question overlap")
    best = max((_lexical_similarity(row["text"], _text(old)), row["id"], old.get("id"), str(path.relative_to(ROOT)))
               for row in rows for path, old in history)
    if best[0] >= MAX_PRIOR_SIMILARITY:
        raise ValueError(f"P19 too similar to prior data: {best}")
    return {
        "dataset_sha256": lock["manifest"]["splits"]["holdout"]["sha256"],
        "prior_rows": len(history), "prior_max_similarity": best,
        "gold_supported_top1": supported_top1, "diagnostic_strata": groups,
        "contract_version": contract.version, "contract_sha256": contract.fingerprint,
        "corpus_sha256": corpus.fingerprint,
        "scope": "self-authored synthetic failure-targeted data; no human gold review; no model run",
    }


if __name__ == "__main__":
    print(json.dumps(validate(), ensure_ascii=False, indent=2))
