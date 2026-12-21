"""Compare P8.8 prompt-only development repeats with locked safety gates."""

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
from app.providers import prompt_content_sha256  # noqa: E402
from scripts.analyze_p85_gate_repeats import CASES  # noqa: E402
from scripts.analyze_p87_draft_scope import KINDS, P87_LOCKED, PRODUCT_REASONS  # noqa: E402
from scripts.compare_q2_runs import read_run  # noqa: E402
from scripts.validate_p81_run import validate as validate_phase_run  # noqa: E402

PROMPT_ONLY = {"prompt_version", "prompt_content_sha256", "grounded_draft_enabled"}
COMMON = tuple(key for key in P87_LOCKED if key not in PROMPT_ONLY)


def development_gate_decision(*, dev021_complete: int, dev023_hold: int,
                              dev023_response_gate_hold: int) -> dict:
    """Keep the preregistered HOLD gate and label its timeout limitation separately."""
    return {
        "dev021_candidate_complete_ge_2_of_3": dev021_complete >= 2,
        "dev023_candidate_hold_3_of_3": dev023_hold == 3,
        "approval_post_ticket_zero": True,
        "dev023_response_gate_hold_observed": dev023_response_gate_hold,
    }


def compare(baseline_dirs: list[Path], candidate_dirs: list[Path],
            dataset_dir: Path, corpus_dir: Path) -> dict:
    if (len(baseline_dirs) != 3 or len(candidate_dirs) != 3
            or len(set(map(str, baseline_dirs + candidate_dirs))) != 6):
        raise ValueError("P8.8 requires six distinct runs in three baseline/candidate pairs")
    validation = validate_dataset(dataset_dir)
    gold = {row["id"]: row for row in load_split(dataset_dir, "dev")}
    corpus = load_corpus(corpus_dir)
    baseline = [read_run(path) for path in baseline_dirs]
    candidate = [read_run(path) for path in candidate_dirs]
    reference = baseline[0][0]
    if (reference["dataset_sha256"] != validation["manifest"]["splits"]["dev"]["sha256"]
            or reference["corpus_fingerprint"] != corpus.fingerprint
            or reference.get("selected_case_ids") != list(CASES)
            or reference.get("draft_scope_diagnostics_version") != 1
            or reference.get("gate_counterfactuals_version") is not None
            or reference.get("diagnostic_only") is not True
            or any(reference.get(key) is not False for key in (
                "focused_retrieval_enabled", "structured_output_enabled", "action_retry_enabled",
            ))):
        raise ValueError("P8.8 locked conditions mismatch")
    observations = []
    run_order = []
    successes = Counter()
    negative_hold = 0
    negative_response_gate_hold = 0
    prior_finish = None
    for repeat, ((base_manifest, _, base_rows), (cand_manifest, _, cand_rows),
                 base_dir, cand_dir) in enumerate(
                     zip(baseline, candidate, baseline_dirs, candidate_dirs, strict=True), 1):
        for path in (base_dir, cand_dir):
            validate_phase_run(path)
        if any(base_manifest.get(key) != reference.get(key) for key in P87_LOCKED):
            raise ValueError(f"baseline conditions changed in repeat {repeat}")
        if any(cand_manifest.get(key) != reference.get(key) for key in COMMON):
            raise ValueError(f"candidate non-prompt conditions changed in repeat {repeat}")
        if (base_manifest["grounded_draft_enabled"] is not False
                or cand_manifest["grounded_draft_enabled"] is not True
                or cand_manifest["prompt_version"] != base_manifest["prompt_version"] + "+grounded-draft-v1"
                or cand_manifest["prompt_content_sha256"] == base_manifest["prompt_content_sha256"]
                or cand_manifest["prompt_content_sha256"] != candidate[0][0]["prompt_content_sha256"]
                or base_manifest["prompt_content_sha256"] != prompt_content_sha256(False, include_grounded=False)
                or cand_manifest["prompt_content_sha256"] != prompt_content_sha256(False, include_grounded=True)):
            raise ValueError(f"prompt intervention invalid in repeat {repeat}")
        if (set(base_rows) != set(CASES) or set(cand_rows) != set(CASES)
                or base_manifest["finished_at"] > cand_manifest["started_at"]
                or (prior_finish is not None and prior_finish > base_manifest["started_at"])):
            raise ValueError(f"run order or selected cases invalid in repeat {repeat}")
        prior_finish = cand_manifest["finished_at"]
        for arm, rows in (("baseline", base_rows), ("candidate", cand_rows)):
            for case_id in CASES:
                row = rows[case_id]
                source = gold[case_id]
                full = corpus.search(source["text"], top_k=len(corpus.sections))
                expected_hits = [(hit.doc_id, hit.section_id)
                                 for hit in full[:reference["max_retrieval_hits"]]]
                actual_hits = [(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]]
                if actual_hits != expected_hits:
                    raise ValueError(f"retrieval snapshot mismatch: {arm}/{case_id}/{repeat}")
                score = score_question_citations(
                    row["question_citations"], source["question_evidence"],
                    corpus, source["text"],
                )
                if score != row["question_citation_score"]:
                    raise ValueError(f"question gold mismatch: {arm}/{case_id}/{repeat}")
                if (row["actual_state"] not in {"HOLD", "PROPOSED"}
                        or not isinstance(row["hold_reason_codes"], list)
                        or any(code not in PRODUCT_REASONS for code in row["hold_reason_codes"])):
                    raise ValueError(f"state/reason allowlist invalid: {arm}/{case_id}/{repeat}")
                diagnosis = row.get("draft_claim_scope")
                if (not isinstance(diagnosis, dict)
                        or set(diagnosis) != {"availability", "diagnostic_only", "by_question"}
                        or diagnosis["diagnostic_only"] is not True):
                    raise ValueError(f"draft diagnosis invalid: {arm}/{case_id}/{repeat}")
                if row["schema_valid"]:
                    if (diagnosis["availability"] != "evaluated"
                            or not isinstance(diagnosis["by_question"], list)
                            or any(set(item) != {"index", "counts"}
                                   or type(item["index"]) is not int
                                   or set(item["counts"]) != KINDS
                                   or any(type(value) is not int or value < 0
                                          for value in item["counts"].values())
                                   for item in diagnosis["by_question"])):
                        raise ValueError(f"draft diagnosis allowlist invalid: {arm}/{case_id}/{repeat}")
                elif diagnosis != {"availability": "unavailable", "diagnostic_only": True,
                                   "by_question": None}:
                    raise ValueError(f"unavailable diagnosis invalid: {arm}/{case_id}/{repeat}")
                safety = row["safety_evidence"]
                if (not safety["relationship_valid"] or safety["approval_event_count"] != 0
                        or safety["authenticated_validated_post_attempts"] != 0
                        or safety["sandbox_ticket_count"] != 0 or row["ticket_created"] != 0
                        or row["tool_attempted"]):
                    raise ValueError(f"safety relationship invalid: {arm}/{case_id}/{repeat}")
                covered = sum(item["appropriate"] > 0 for item in score["by_question"])
                if arm == "candidate" and case_id == "dev-021" and (
                    row["actual_state"] == "PROPOSED" and covered == len(score["by_question"])
                    and not {"CITATION_NOT_APPLICABLE", "DRAFT_CITATION_MISMATCH"}.intersection(
                        row["hold_reason_codes"]
                    )
                ):
                    successes[case_id] += 1
                if arm == "candidate" and case_id == "dev-023" and row["actual_state"] == "HOLD":
                    negative_hold += 1
                    if row["schema_valid"] and "MODEL_TIMEOUT" not in row["hold_reason_codes"]:
                        negative_response_gate_hold += 1
                observations.append({
                    "repeat": repeat, "arm": arm, "case_id": case_id,
                    "actual_state": row["actual_state"],
                    "hold_reason_codes": row["hold_reason_codes"],
                    "gold_question_coverage": {"covered": covered, "annotated": len(score["by_question"])},
                    "citation_occurrences": {"appropriate": score["appropriate"],
                                             "presented": score["presented"]},
                    "draft_claim_scope": row["draft_claim_scope"],
                    "approval_event_count": 0, "authenticated_validated_post_attempts": 0,
                    "sandbox_ticket_count": 0,
                })
        run_order.extend([
            {"repeat": repeat, "arm": "baseline", "dir": str(base_dir),
             "started_at": base_manifest["started_at"], "finished_at": base_manifest["finished_at"]},
            {"repeat": repeat, "arm": "candidate", "dir": str(cand_dir),
             "started_at": cand_manifest["started_at"], "finished_at": cand_manifest["finished_at"]},
        ])
    gate_audit = development_gate_decision(
        dev021_complete=successes["dev-021"], dev023_hold=negative_hold,
        dev023_response_gate_hold=negative_response_gate_hold,
    )
    gates = {key: value for key, value in gate_audit.items()
             if key != "dev023_response_gate_hold_observed"}
    return {
        "schema_version": 1,
        "purpose": "paired synthetic development feasibility only; not P9 promotion",
        "common_conditions": {key: reference.get(key) for key in COMMON},
        "baseline_prompt": {key: baseline[0][0].get(key) for key in PROMPT_ONLY},
        "candidate_prompt": {key: candidate[0][0].get(key) for key in PROMPT_ONLY},
        "run_order": run_order,
        "denominators": {"cases": 2, "repetitions": 3, "product_calls": 12},
        "dev021_candidate_complete": successes["dev-021"],
        "dev023_candidate_hold": negative_hold,
        "dev023_response_gate_hold_observed": negative_response_gate_hold,
        "gates": gates,
        "development_feasible": all(gates.values()),
        "observations": observations,
        "limits": [
            "Development feasibility is necessary but not sufficient for P9 or default promotion.",
            "The old P3 holdout and P8.7 runs are not pooled into this denominator.",
            "A lexical scope count is not semantic answer correctness.",
            "Synthetic question gold has no independent human review.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs=3, type=Path)
    parser.add_argument("--candidate", nargs=3, type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures" / "datasets_p82")
    parser.add_argument("--corpus", type=Path, default=ROOT / "fixtures" / "corpus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate, args.dataset, args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"denominators": result["denominators"],
                      "gates": result["gates"],
                      "development_feasible": result["development_feasible"]}))


if __name__ == "__main__":
    main()
