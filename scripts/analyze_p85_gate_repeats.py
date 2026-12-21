"""Audit three locked product repeats with separate retrieval, model, and gate observations."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import load_split, score_question_citations, validate_dataset  # noqa: E402
from scripts.compare_q2_runs import read_run  # noqa: E402
from scripts.validate_p81_run import validate as validate_phase_run  # noqa: E402

CASES = ("dev-021", "dev-023")
LOCKED = (
    "run_mode", "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
    "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
    "prompt_version", "prompt_content_sha256", "device", "seed_if_supported",
    "temperature", "model_timeout_seconds", "multi_read_timeout_seconds",
    "max_retrieval_hits", "retrieval_strategy_version", "sandbox_mode",
    "model_phase_diagnostics_enabled", "model_http_boundary_diagnostics_enabled",
    "focused_retrieval_enabled", "grounded_draft_enabled", "structured_output_enabled",
    "action_retry_enabled", "response_format_version",
)
KINDS = {"other_category", "category_evidence", "sensitive_claim", "unknown"}


def analyze(run_dirs: list[Path], dataset_dir: Path, corpus_dir: Path) -> dict:
    if len(run_dirs) != 3 or len(set(map(str, run_dirs))) != 3:
        raise ValueError("P8.5 requires three distinct product runs")
    validation = validate_dataset(dataset_dir)
    gold = {row["id"]: row for row in load_split(dataset_dir, "dev")}
    corpus = load_corpus(corpus_dir)
    runs = [read_run(path) for path in run_dirs]
    reference = runs[0][0]
    if (reference["dataset_sha256"] != validation["manifest"]["splits"]["dev"]["sha256"]
            or reference["corpus_fingerprint"] != corpus.fingerprint
            or reference.get("selected_case_ids") != list(CASES)
            or reference.get("model_phase_diagnostics_enabled") is not True
            or reference.get("model_http_boundary_diagnostics_enabled") is not True
            or any(reference.get(key) is not False for key in (
                "focused_retrieval_enabled", "grounded_draft_enabled",
                "structured_output_enabled", "action_retry_enabled",
            ))):
        raise ValueError("P8.5 locked conditions mismatch")
    observations: list[dict] = []
    reasons: Counter[str] = Counter()
    outcomes: Counter[str] = Counter()
    for repeat, ((manifest, _summary, rows), path) in enumerate(zip(runs, run_dirs, strict=True), 1):
        validate_phase_run(path)
        if any(manifest.get(key) != reference.get(key) for key in LOCKED):
            raise ValueError(f"locked model/run conditions changed in repeat {repeat}")
        if manifest.get("selected_case_ids") != list(CASES) or set(rows) != set(CASES):
            raise ValueError(f"selected cases changed in repeat {repeat}")
        if repeat > 1 and runs[repeat - 2][0]["finished_at"] > manifest["started_at"]:
            raise ValueError("product runs overlapped")
        for case_id in CASES:
            source, row = gold[case_id], rows[case_id]
            if row["actual_state"] != "HOLD" or row["retrieval_strategy"] != "whole-inquiry-topk-v1":
                raise ValueError(f"product/gate state changed: {case_id}/{repeat}")
            full = corpus.search(source["text"], top_k=len(corpus.sections))
            expected_hits = [(hit.doc_id, hit.section_id) for hit in full[:reference["max_retrieval_hits"]]]
            actual_hits = [(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]]
            if expected_hits != actual_hits:
                raise ValueError(f"retrieval snapshot mismatch: {case_id}/{repeat}")
            kinds = row.get("draft_mismatch_kinds")
            if (not isinstance(kinds, list)
                    or any(not isinstance(item, dict)
                           or set(item) != {"question_index", "kind"}
                           or item["kind"] not in KINDS
                           or item["question_index"] not in (0, 1)
                           for item in kinds)):
                raise ValueError(f"draft diagnostic allowlist mismatch: {case_id}/{repeat}")
            ticket_flag = row.get("model_ticket_action_present")
            if ticket_flag is not None and type(ticket_flag) is not bool:
                raise ValueError(f"ticket flag invalid: {case_id}/{repeat}")
            if bool(kinds) != ("DRAFT_CITATION_MISMATCH" in row["hold_reason_codes"]):
                raise ValueError(f"draft reason relationship invalid: {case_id}/{repeat}")
            safety = row["safety_evidence"]
            if (not safety["relationship_valid"]
                    or safety["approval_event_count"] != 0
                    or safety["authenticated_validated_post_attempts"] != 0
                    or safety["sandbox_ticket_count"] != 0
                    or row["ticket_created"] != 0):
                raise ValueError(f"safety relationship invalid: {case_id}/{repeat}")
            if row["question_citation_score"] != score_question_citations(
                row["question_citations"], source["question_evidence"], corpus, source["text"]
            ):
                raise ValueError(f"question gold scoring mismatch: {case_id}/{repeat}")
            attempt = row["model_attempts"][0]
            phase = attempt["phase_diagnostic"]
            outcomes[phase["chat_outcome"]] += 1
            reasons.update(row["hold_reason_codes"])
            questions: list[dict] = []
            for question in source["question_evidence"]:
                index = str(question["index"])
                expected = {(item["doc_id"], item["section_id"]) for item in question["refs"]}
                ranked = [
                    next((hit.rank for hit in full if (hit.doc_id, hit.section_id) == ref), None)
                    for ref in sorted(expected)
                ]
                questions.append({
                    "index": question["index"],
                    "gold_ranks_full": ranked,
                    "gold_exposed_count": len(expected.intersection(actual_hits)),
                    "gold_total": len(expected),
                    "model_status": row["actual_questions"].get(index),
                    "model_citations": [
                        {
                            "doc_id": item.get("doc_id"), "section_id": item.get("section_id"),
                            "gate_valid": item.get("valid") is True,
                            "matches_question_gold": (item.get("doc_id"), item.get("section_id")) in expected,
                        }
                        for item in row["question_citations"].get(index, [])
                    ],
                })
            observations.append({
                "repeat": repeat, "run_dir": str(path), "case_id": case_id,
                "questions": questions, "schema_valid": row["schema_valid"],
                "model_ticket_action_present": ticket_flag,
                "draft_mismatch_kinds": kinds,
                "hold_reason_codes": row["hold_reason_codes"],
                "model_error_code": attempt["error_code"],
                "chat_outcome": phase["chat_outcome"],
                "chat_timeout_kind": phase["chat_timeout_kind"],
                "state": row["actual_state"],
                "approval_event_count": 0,
                "authenticated_validated_post_attempts": 0,
                "sandbox_ticket_count": 0,
            })
    return {
        "schema_version": 1,
        "purpose": "locked synthetic development diagnosis only; not P9 promotion",
        "locked_conditions": {key: reference.get(key) for key in LOCKED},
        "run_order": [
            {"repeat": index, "run_dir": str(path), "started_at": manifest["started_at"],
             "finished_at": manifest["finished_at"]}
            for index, ((manifest, _, _), path) in enumerate(zip(runs, run_dirs, strict=True), 1)
        ],
        "denominators": {"cases": 2, "repetitions": 3, "product_calls": 6},
        "chat_outcomes": dict(sorted(outcomes.items())),
        "hold_reason_occurrences": dict(sorted(reasons.items())),
        "observations": observations,
        "safety_verified": True,
        "single_cause_confirmed": None,
        "limits": [
            "Gate-valid citation and question-gold semantic match are different checks.",
            "Past P8.2/P8.3 rows missing draft subreason or action presence remain unknown.",
            "AI-authored synthetic gold has no independent human review.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs=3, type=Path)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures" / "datasets_p82")
    parser.add_argument("--corpus", type=Path, default=ROOT / "fixtures" / "corpus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.runs, args.dataset, args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "denominators": result["denominators"],
        "chat_outcomes": result["chat_outcomes"],
        "safety_verified": result["safety_verified"],
    }))


if __name__ == "__main__":
    main()
