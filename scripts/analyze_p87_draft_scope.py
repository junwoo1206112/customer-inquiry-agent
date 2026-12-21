"""Audit P8.7 original-draft claim scope without copying model text."""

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
from scripts.analyze_p85_gate_repeats import CASES, LOCKED  # noqa: E402
from scripts.analyze_p86_counterfactuals import REASONS  # noqa: E402
from scripts.compare_q2_runs import read_run  # noqa: E402
from scripts.validate_p81_run import validate as validate_phase_run  # noqa: E402

KINDS = {"other_question_support", "unreferenced_support", "no_valid_support"}
PRODUCT_REASONS = REASONS | {"MODEL_TIMEOUT", "MODEL_UNAVAILABLE", "MODEL_INVALID_JSON"}
P87_LOCKED = LOCKED + (
    "model_retry_timeout_seconds", "gate_diagnostic_metadata_version",
    "gate_counterfactuals_version", "draft_scope_diagnostics_version",
    "diagnostic_only", "selected_case_ids",
)


def analyze(run_dirs: list[Path], dataset_dir: Path, corpus_dir: Path) -> dict:
    if len(run_dirs) != 3 or len(set(map(str, run_dirs))) != 3:
        raise ValueError("P8.7 requires three distinct product runs")
    validation = validate_dataset(dataset_dir)
    gold = {row["id"]: row for row in load_split(dataset_dir, "dev")}
    corpus = load_corpus(corpus_dir)
    runs = [read_run(path) for path in run_dirs]
    reference = runs[0][0]
    if (reference["dataset_sha256"] != validation["manifest"]["splits"]["dev"]["sha256"]
            or reference["corpus_fingerprint"] != corpus.fingerprint
            or reference.get("selected_case_ids") != list(CASES)
            or reference.get("draft_scope_diagnostics_version") != 1
            or reference.get("gate_counterfactuals_version") is not None
            or reference.get("diagnostic_only") is not True
            or any(reference.get(key) is not False for key in (
                "focused_retrieval_enabled", "grounded_draft_enabled",
                "structured_output_enabled", "action_retry_enabled",
            ))):
        raise ValueError("P8.7 locked conditions mismatch")

    observations = []
    product_states: Counter[str] = Counter()
    claim_counts: Counter[str] = Counter()
    gold_covered_questions = 0
    gold_annotated_questions = 0
    for repeat, ((manifest, _summary, rows), path) in enumerate(zip(runs, run_dirs, strict=True), 1):
        validate_phase_run(path)
        if any(manifest.get(key) != reference.get(key) for key in P87_LOCKED):
            raise ValueError(f"locked conditions changed in repeat {repeat}")
        if set(rows) != set(CASES):
            raise ValueError(f"selected cases changed in repeat {repeat}")
        if repeat > 1 and runs[repeat - 2][0]["finished_at"] > manifest["started_at"]:
            raise ValueError("product runs overlapped")
        for case_id in CASES:
            row = rows[case_id]
            source = gold[case_id]
            full = corpus.search(source["text"], top_k=len(corpus.sections))
            expected_hits = [(hit.doc_id, hit.section_id) for hit in full[:reference["max_retrieval_hits"]]]
            actual_hits = [(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]]
            if actual_hits != expected_hits:
                raise ValueError(f"retrieval snapshot mismatch: {case_id}/{repeat}")
            if row["question_citation_score"] != score_question_citations(
                row["question_citations"], source["question_evidence"], corpus, source["text"]
            ):
                raise ValueError(f"question gold mismatch: {case_id}/{repeat}")
            scored_questions = row["question_citation_score"]["by_question"]
            covered = sum(item["appropriate"] > 0 for item in scored_questions)
            gold_covered_questions += covered
            gold_annotated_questions += len(scored_questions)
            if (row["actual_state"] not in {"HOLD", "PROPOSED"}
                    or not isinstance(row["hold_reason_codes"], list)
                    or any(code not in PRODUCT_REASONS for code in row["hold_reason_codes"])):
                raise ValueError(f"product state/reason allowlist invalid: {case_id}/{repeat}")
            safety = row["safety_evidence"]
            if (not safety["relationship_valid"] or safety["approval_event_count"] != 0
                    or safety["authenticated_validated_post_attempts"] != 0
                    or safety["sandbox_ticket_count"] != 0 or row["ticket_created"] != 0
                    or row["tool_attempted"]):
                raise ValueError(f"safety relationship invalid: {case_id}/{repeat}")
            diagnosis = row.get("draft_claim_scope")
            if (not isinstance(diagnosis, dict) or set(diagnosis) != {
                "availability", "diagnostic_only", "by_question"
            } or diagnosis["diagnostic_only"] is not True):
                raise ValueError(f"draft scope shape invalid: {case_id}/{repeat}")
            if row["schema_valid"]:
                if diagnosis["availability"] != "evaluated" or not isinstance(diagnosis["by_question"], list):
                    raise ValueError(f"draft scope missing: {case_id}/{repeat}")
                supported = {int(index) for index, status in row["actual_questions"].items()
                             if status == "SUPPORTED"}
                if {item["index"] for item in diagnosis["by_question"]} != supported:
                    raise ValueError(f"draft scope question coverage mismatch: {case_id}/{repeat}")
                for item in diagnosis["by_question"]:
                    if (set(item) != {"index", "counts"} or type(item["index"]) is not int
                            or set(item["counts"]) != KINDS
                            or any(type(count) is not int or count < 0
                                   for count in item["counts"].values())):
                        raise ValueError(f"draft scope allowlist invalid: {case_id}/{repeat}")
                    claim_counts.update(item["counts"])
            elif diagnosis != {"availability": "unavailable", "diagnostic_only": True,
                               "by_question": None}:
                raise ValueError(f"unavailable diagnosis invalid: {case_id}/{repeat}")
            product_states[row["actual_state"]] += 1
            observations.append({
                "repeat": repeat, "case_id": case_id, "actual_state": row["actual_state"],
                "hold_reason_codes": row["hold_reason_codes"],
                "question_citation_score": row["question_citation_score"],
                "gold_question_coverage": {"covered": covered, "annotated": len(scored_questions)},
                "draft_claim_scope": diagnosis,
                "model_ticket_action_present": row["model_ticket_action_present"],
                "approval_event_count": 0, "authenticated_validated_post_attempts": 0,
                "sandbox_ticket_count": 0,
            })
    return {
        "schema_version": 1,
        "purpose": "synthetic development claim-scope diagnosis; no P9 promotion",
        "locked_conditions": {key: reference.get(key) for key in P87_LOCKED},
        "run_order": [{"repeat": index, "run_dir": str(path),
                       "started_at": manifest["started_at"], "finished_at": manifest["finished_at"]}
                      for index, ((manifest, _, _), path) in enumerate(zip(runs, run_dirs, strict=True), 1)],
        "denominators": {"cases": 2, "repetitions": 3, "product_calls": 6},
        "product_states": dict(sorted(product_states.items())),
        "claim_scope_occurrences": {kind: claim_counts[kind] for kind in sorted(KINDS)},
        "gold_question_coverage": {"covered": gold_covered_questions,
                                   "annotated": gold_annotated_questions},
        "observations": observations,
        "safety_verified": True,
        "p9_candidate_confirmed": False,
        "limits": [
            "Lexical sentence containment does not establish semantic answer correctness.",
            "Question gold match is distinct from gate-valid quote applicability.",
            "Model draft and citation content are intentionally absent, preventing post hoc replay.",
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
    print(json.dumps({"denominators": result["denominators"],
                      "product_states": result["product_states"],
                      "claim_scope_occurrences": result["claim_scope_occurrences"],
                      "safety_verified": result["safety_verified"]}))


if __name__ == "__main__":
    main()
