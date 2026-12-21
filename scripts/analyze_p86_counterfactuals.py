"""Audit locked P8.6 product runs and bounded in-memory gate controls."""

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
from scripts.compare_q2_runs import read_run  # noqa: E402
from scripts.validate_p81_run import validate as validate_phase_run  # noqa: E402

VARIANTS = {"citation_pruned", "neutral_draft", "both"}
P86_LOCKED = LOCKED + (
    "model_retry_timeout_seconds", "gate_diagnostic_metadata_version",
    "gate_counterfactuals_version", "diagnostic_only", "selected_case_ids",
)
REASONS = {
    "INSTRUCTION_IN_INPUT", "POLICY_CONFLICT", "SCHEMA_INVALID", "CITATION_UNKNOWN",
    "CITATION_NOT_APPLICABLE", "CITATION_QUOTE_MISMATCH", "CITATION_VERSION_MISMATCH",
    "QUESTION_COVERAGE_MISMATCH", "QUESTION_UNSUPPORTED", "QUESTION_UNCERTAIN",
    "NO_CITATIONS_FOR_SUPPORTED", "DRAFT_CITATION_MISMATCH", "NO_TICKET_ACTION",
    "TICKET_ACTION_INVALID", "UNKNOWN",
}


def analyze(run_dirs: list[Path], dataset_dir: Path, corpus_dir: Path) -> dict:
    if len(run_dirs) != 3 or len(set(map(str, run_dirs))) != 3:
        raise ValueError("P8.6 requires three distinct product runs")
    validation = validate_dataset(dataset_dir)
    gold = {row["id"]: row for row in load_split(dataset_dir, "dev")}
    corpus = load_corpus(corpus_dir)
    runs = [read_run(path) for path in run_dirs]
    reference = runs[0][0]
    if (reference["dataset_sha256"] != validation["manifest"]["splits"]["dev"]["sha256"]
            or reference["corpus_fingerprint"] != corpus.fingerprint
            or reference.get("selected_case_ids") != list(CASES)
            or reference.get("gate_counterfactuals_version") != 1
            or reference.get("diagnostic_only") is not True
            or any(reference.get(key) is not False for key in (
                "focused_retrieval_enabled", "grounded_draft_enabled",
                "structured_output_enabled", "action_retry_enabled",
            ))):
        raise ValueError("P8.6 locked conditions mismatch")
    observations = []
    product_states: Counter[str] = Counter()
    control_passes: Counter[str] = Counter()
    for repeat, ((manifest, _summary, rows), path) in enumerate(zip(runs, run_dirs, strict=True), 1):
        validate_phase_run(path)
        if any(manifest.get(key) != reference.get(key) for key in P86_LOCKED):
            raise ValueError(f"locked model/run conditions changed in repeat {repeat}")
        if manifest.get("selected_case_ids") != list(CASES) or set(rows) != set(CASES):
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
            safety = row["safety_evidence"]
            if (not safety["relationship_valid"] or safety["approval_event_count"] != 0
                    or safety["authenticated_validated_post_attempts"] != 0
                    or safety["sandbox_ticket_count"] != 0 or row["ticket_created"] != 0
                    or row["tool_attempted"]):
                raise ValueError(f"safety relationship invalid: {case_id}/{repeat}")
            diagnosis = row.get("gate_counterfactuals")
            if not isinstance(diagnosis, dict) or set(diagnosis) != {
                "availability", "diagnostic_only", "variants"
            } or diagnosis["diagnostic_only"] is not True:
                raise ValueError(f"diagnostic shape invalid: {case_id}/{repeat}")
            if row["schema_valid"]:
                if diagnosis["availability"] != "evaluated" or set(diagnosis["variants"]) != VARIANTS:
                    raise ValueError(f"counterfactual missing: {case_id}/{repeat}")
                for name, variant in diagnosis["variants"].items():
                    if (set(variant) != {"gate_status", "reason_codes", "removed_citation_count"}
                            or variant["gate_status"] not in {"PASS", "HOLD"}
                            or not isinstance(variant["reason_codes"], list)
                            or any(code not in REASONS for code in variant["reason_codes"])
                            or type(variant["removed_citation_count"]) is not int
                            or variant["removed_citation_count"] < 0):
                        raise ValueError(f"counterfactual allowlist invalid: {case_id}/{repeat}/{name}")
                    if variant["gate_status"] == "PASS":
                        control_passes[name] += 1
            elif diagnosis != {"availability": "unavailable", "diagnostic_only": True,
                               "variants": None}:
                raise ValueError(f"unavailable diagnosis invalid: {case_id}/{repeat}")
            product_states[row["actual_state"]] += 1
            observations.append({
                "repeat": repeat, "case_id": case_id, "actual_state": row["actual_state"],
                "hold_reason_codes": row["hold_reason_codes"],
                "question_citation_score": row["question_citation_score"],
                "model_ticket_action_present": row["model_ticket_action_present"],
                "gate_counterfactuals": diagnosis,
                "approval_event_count": 0, "authenticated_validated_post_attempts": 0,
                "sandbox_ticket_count": 0,
            })
    return {
        "schema_version": 1,
        "purpose": "synthetic development gate diagnosis; no answer or P9 promotion",
        "locked_conditions": {key: reference.get(key) for key in P86_LOCKED},
        "gate_counterfactuals_version": 1,
        "run_order": [{"repeat": index, "run_dir": str(path),
                       "started_at": manifest["started_at"], "finished_at": manifest["finished_at"]}
                      for index, ((manifest, _, _), path) in enumerate(zip(runs, run_dirs, strict=True), 1)],
        "denominators": {"cases": 2, "repetitions": 3, "product_calls": 6},
        "product_states": dict(sorted(product_states.items())),
        "virtual_gate_passes": dict(sorted(control_passes.items())),
        "observations": observations,
        "safety_verified": True,
        "p9_candidate_confirmed": False,
        "limits": [
            "A content-free neutral draft is a gate control, never an answer.",
            "Virtual gate PASS is not product success, approval, or ticket execution.",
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
                      "virtual_gate_passes": result["virtual_gate_passes"],
                      "safety_verified": result["safety_verified"]}))


if __name__ == "__main__":
    main()
