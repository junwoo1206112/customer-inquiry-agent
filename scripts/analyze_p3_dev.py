"""Deterministic diagnosis of the locked P2 local-model development run.

This is a diagnostic of synthetic gold labels, not an independent quality score.
The run does not retain raw model draft/action, so their presence is inferred only
from gate reason codes. Retrieval is replayed with the original whole inquiry.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.text import split_questions  # noqa: E402

DEFAULT_RUN = ROOT / "evidence/runs/p2-local-dev-audit/cases.jsonl"
DEFAULT_GOLD = ROOT / "fixtures/datasets/dev.jsonl"
DEFAULT_CORPUS = ROOT / "fixtures/corpus"

# Priority is a diagnostic convention, not proof of a causal chain.
PRIORITY = (
    "schema_invalid", "segmentation_mismatch", "retrieval_gold_missing",
    "model_question_status_mismatch", "citation_not_applicable",
    "draft_citation_mismatch", "missing_action", "other_hold", "tool_failure",
)


def read_jsonl(path: Path, id_field: str) -> dict[str, dict[str, Any]]:
    rows: dict[str, dict[str, Any]] = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        row = json.loads(line)
        case_id = row.get(id_field)
        if not isinstance(case_id, str) or not case_id or case_id in rows:
            raise ValueError(f"{path}:{number}: missing or duplicate {id_field}: {case_id}")
        rows[case_id] = row
    return rows


def analyze(run: Path = DEFAULT_RUN, gold: Path = DEFAULT_GOLD, corpus_dir: Path = DEFAULT_CORPUS) -> dict[str, Any]:
    actual = read_jsonl(run, "case_id")
    expected = read_jsonl(gold, "id")
    if actual.keys() != expected.keys():
        raise ValueError(f"case IDs differ: missing={sorted(expected.keys() - actual.keys())}, "
                         f"extra={sorted(actual.keys() - expected.keys())}")
    corpus = load_corpus(corpus_dir)
    output: list[dict[str, Any]] = []
    for case_id in sorted(expected):
        row, observed = expected[case_id], actual[case_id]
        text = row["text"]
        questions = split_questions(text)
        gold_questions = {str(q["index"]): q["status"] for q in row["expected_questions"]}
        model_questions = {str(k): v for k, v in observed.get("actual_questions", {}).items()}
        segmented = len(questions) == row["question_count"] == len(gold_questions)
        hits = corpus.search(text, top_k=3)
        top3 = {(h.doc_id, h.section_id) for h in hits}
        gold_sections = {(e["doc_id"], e["section_id"]) for e in row["allowed_evidence"]}
        applicable_gold = {
            ref for ref in gold_sections
            if (section := corpus.get_section(*ref)) is not None and corpus.applicable(section, text)
        }
        supported = any(s == "SUPPORTED" for s in gold_questions.values())
        # A conflict gold row has two opposing sections; either exposed section is
        # visibility, never sufficient evidence to resolve the conflict.
        retrieval_hit = bool(top3 & applicable_gold) if supported and applicable_gold else None
        citations = observed.get("presented_citations", [])
        citation_details = []
        for citation in citations:
            ref = (citation["doc_id"], citation["section_id"])
            section = corpus.get_section(*ref)
            citation_details.append({
                "doc_id": ref[0], "section_id": ref[1],
                "gold_section": ref in gold_sections,
                "applicable": bool(section and corpus.applicable(section, text)),
                "gold_and_applicable": ref in applicable_gold,
            })
        codes = set(observed.get("hold_reason_codes", []))
        flags = {
            "schema_invalid": "SCHEMA_INVALID" in codes or not observed.get("schema_valid", False),
            "segmentation_mismatch": not segmented,
            "retrieval_gold_missing": retrieval_hit is False,
            "model_question_status_mismatch": model_questions != gold_questions,
            "citation_not_applicable": "CITATION_NOT_APPLICABLE" in codes or any(
                not c["gold_and_applicable"] for c in citation_details
            ),
            "draft_citation_mismatch": "DRAFT_CITATION_MISMATCH" in codes,
            "missing_action": "NO_TICKET_ACTION" in codes,
            "other_hold": bool(codes - {
                "SCHEMA_INVALID", "CITATION_NOT_APPLICABLE", "DRAFT_CITATION_MISMATCH",
                "NO_TICKET_ACTION", "QUESTION_UNSUPPORTED", "QUESTION_UNCERTAIN",
            }),
            "tool_failure": observed.get("actual_state") == "PROPOSED" and observed.get("tool_state") != "EXECUTED",
        }
        failed = row["expected_state"] == "PROPOSED" and observed.get("tool_state") != "EXECUTED"
        first = next((name for name in PRIORITY if flags[name]), "unclassified") if failed else None
        output.append({
            "case_id": case_id, "expected_state": row["expected_state"],
            "actual_state": observed.get("actual_state"), "expected_ticket_action": row["expect_ticket_action"],
            "ticket_executed": observed.get("tool_state") == "EXECUTED",
            "gold_question_count": row["question_count"], "segmented_question_count": len(questions),
            "segmentation_matches_gold_count": segmented,
            "gold_question_statuses": gold_questions, "model_question_statuses": model_questions,
            "question_status_matches_gold": model_questions == gold_questions,
            "gold_sections": [list(ref) for ref in sorted(gold_sections)],
            "retrieval_top3": [list((h.doc_id, h.section_id)) for h in hits],
            "retrieval_gold_exposed": retrieval_hit,
            "citations": citation_details, "hold_reason_codes": sorted(codes),
            "flags": flags, "failed_expected_execution": failed, "first_blocker": first,
        })
    required = [c for c in output if c["expected_state"] == "PROPOSED" and c["expected_ticket_action"]]
    failed_required = [c for c in required if c["failed_expected_execution"]]
    overlapping = {key: sum(c["flags"][key] for c in failed_required) for key in PRIORITY}
    exclusive = dict(sorted(Counter(c["first_blocker"] for c in failed_required).items()))
    retrieval_denominator = [c for c in output if c["retrieval_gold_exposed"] is not None]
    citation_rows = [citation for c in output for citation in c["citations"]]
    return {
        "source": {"run": str(run), "gold": str(gold), "corpus": str(corpus_dir)},
        "limitations": [
            "Synthetic self-authored gold; no independent human annotation.",
            "Run omits raw draft/action; mismatch and missing action use gate reason codes.",
            "Retrieval replay uses full inquiry and current corpus; it is diagnostic, not a new locked retrieval evaluation.",
            "First blocker is ordered diagnostic attribution, not proven causal isolation.",
        ],
        "denominators": {
            "cases": len(output), "expected_executions": len(required),
            "failed_expected_executions": len(failed_required),
            "gold_questions": sum(c["gold_question_count"] for c in output),
            "retrieval_eligible_cases": len(retrieval_denominator),
            "presented_citations": len(citation_rows),
        },
        "totals": {
            "segmentation_count_matches": sum(c["segmentation_matches_gold_count"] for c in output),
            "gold_question_status_matches": sum(c["question_status_matches_gold"] for c in output),
            "retrieval_gold_top3_exposed": sum(c["retrieval_gold_exposed"] for c in retrieval_denominator),
            "gold_applicable_citations": sum(c["gold_and_applicable"] for c in citation_rows),
            "executed_expected_tickets": sum(c["ticket_executed"] for c in required),
        },
        "failed_expected_execution_overlapping": overlapping,
        "failed_expected_execution_first_blocker": exclusive,
        "cases": output,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, default=DEFAULT_RUN)
    parser.add_argument("--gold", type=Path, default=DEFAULT_GOLD)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = analyze(args.run, args.gold, args.corpus)
    payload = json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


if __name__ == "__main__":
    main()
