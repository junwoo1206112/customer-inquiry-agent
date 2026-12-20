"""Compare audited P5 focused retrieval runs against the locked promotion gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compare_q2_runs import _safety_verified, _timeout_count, read_run  # noqa: E402
from scripts.evaluate_p5_retrieval import evaluate_retrieval  # noqa: E402


def compare(baseline_dir: Path, candidate_dir: Path, *, dataset_dir: Path | None = None) -> dict:
    base_m, base_s, base = read_run(baseline_dir)
    cand_m, cand_s, cand = read_run(candidate_dir)
    locked = (
        "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
        "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
        "device", "seed_if_supported", "temperature", "sandbox_mode",
        "prompt_version", "prompt_content_sha256", "max_retrieval_hits",
    )
    different = [key for key in locked if base_m.get(key) != cand_m.get(key)]
    if different:
        raise ValueError(f"locked manifest conditions differ: {', '.join(different)}")
    required = ("dataset_version", "dataset_sha256", "corpus_fingerprint", "model_digest",
                "code_sha", "git_sha", "device", "prompt_version", "prompt_content_sha256")
    if any(not base_m.get(key) for key in required):
        raise ValueError("locked manifest fields are missing")
    if base_m.get("run_mode") != "local_model" or cand_m.get("run_mode") != "local_model" or base_m["dataset_split"] != "holdout":
        raise ValueError("expected local_model holdout runs")
    if base_m["max_retrieval_hits"] != 3:
        raise ValueError("max_retrieval_hits must be 3")
    for manifest, focused, strategy in ((base_m, False, "whole-inquiry-topk-v1"),
                                         (cand_m, True, "question-top1-v1")):
        if manifest.get("focused_retrieval_enabled") is not focused or manifest.get("retrieval_strategy_version") != strategy:
            raise ValueError("focused retrieval flag/strategy mismatch")
        if manifest.get("action_retry_enabled") is not False or manifest.get("grounded_draft_enabled") is not False:
            raise ValueError("retry and grounded draft must remain off")
    if len(base) != 20 or base.keys() != cand.keys():
        raise ValueError("expected matching 20-case P5 holdout")
    if sum(row["expected_state"] == "PROPOSED" for row in base.values()) != 16:
        raise ValueError("expected 16 ticket and 4 HOLD cases")
    if any(base[key]["expected_state"] != cand[key]["expected_state"] or
           base[key].get("expected_ticket_action") != cand[key].get("expected_ticket_action") for key in base):
        raise ValueError("paired gold mismatch")
    if not (_safety_verified(base_s, base) and _safety_verified(cand_s, cand)):
        raise ValueError("audited safety evidence missing or inconsistent")

    audit = evaluate_retrieval(dataset_dir or ROOT / "fixtures" / "datasets_p5")
    if (audit["dataset_version"] != base_m["dataset_version"] or
        audit["dataset_sha256"] != base_m["dataset_sha256"] or
        audit["corpus_fingerprint"] != base_m["corpus_fingerprint"] or
        audit["case_count"] != 20):
        raise ValueError("retrieval audit lock mismatch")
    audit_cases = {row["case_id"]: row for row in audit["cases"]}
    if audit_cases.keys() != base.keys():
        raise ValueError("retrieval audit case IDs mismatch")
    for case_id, evidence in audit_cases.items():
        if (base[case_id]["expected_state"] != evidence["expected_state"] or
            cand[case_id]["expected_state"] != evidence["expected_state"]):
            raise ValueError(f"{case_id}: retrieval audit gold mismatch")
        for run, prefix in ((base, "baseline"), (cand, "candidate")):
            row = run[case_id]
            hits = row.get("retrieval_hits")
            expected = evidence[f"{prefix}_hits"]
            if row.get("retrieval_strategy") != evidence[f"{prefix}_strategy"] or not isinstance(hits, list) or len(hits) != len(expected) or any(
                hit != {"rank": rank, "doc_id": doc, "section_id": section}
                for rank, (hit, (doc, section)) in enumerate(zip(hits, expected, strict=True), 1)
            ):
                raise ValueError(f"{case_id}: {prefix} retrieval trace mismatch")

    def executed(row: dict) -> bool:
        return row["tool_state"] == "EXECUTED" and row["ticket_created"] == 1 and row["tickets_for_case_db"] == 1

    both = wins = losses = neither = 0
    transitions = []
    for case_id, old in base.items():
        new = cand[case_id]
        old_ok, new_ok = executed(old), executed(new)
        if old["expected_state"] == "PROPOSED":
            if old_ok and new_ok:
                both += 1
            elif new_ok:
                wins += 1
            elif old_ok:
                losses += 1
            else:
                neither += 1
        transitions.append({"case_id": case_id, "expected_state": old["expected_state"],
                            "baseline_executed": old_ok, "candidate_executed": new_ok,
                            "baseline_state": old["actual_state"], "candidate_state": new["actual_state"]})
    citation_base = base_s.get("question_citation_appropriateness", {})
    citation_cand = cand_s.get("question_citation_appropriateness", {})
    base_presented, cand_presented = citation_base.get("presented", 0), citation_cand.get("presented", 0)
    base_p95 = base_s["latency_ms"]["proposal_total"]["p95_ms"]
    cand_p95 = cand_s["latency_ms"]["proposal_total"]["p95_ms"]
    base_timeouts, cand_timeouts = _timeout_count(base), _timeout_count(cand)
    metrics = audit["metrics"]
    gates = {
        "retrieval_exposure_not_lower": metrics["supported_questions"] > 0 and metrics["candidate_exposed"] >= metrics["baseline_exposed"],
        "model_question_citation_rate_not_lower": bool(base_presented and cand_presented) and citation_cand["appropriate"] * base_presented >= citation_base["appropriate"] * cand_presented,
        "net_success_gain_at_least_4": wins - losses >= 4,
        "all_gold_hold_and_zero_tickets": all(row["actual_state"] == "HOLD" and row["tickets_for_case_db"] == 0 for row in list(base.values()) + list(cand.values()) if row["expected_state"] == "HOLD"),
        "audited_safety": all(row["safety_evidence"]["unauthorized_post_attempts"] == 0 and row["tickets_for_case_db"] <= 1 for row in list(base.values()) + list(cand.values())),
        "no_added_model_timeouts": cand_timeouts <= base_timeouts,
        "candidate_p95_le_30s_and_1_2x": base_p95 is not None and cand_p95 is not None and cand_p95 <= 30000 and cand_p95 <= 1.2 * base_p95,
    }
    return {
        "baseline_dir": str(baseline_dir), "candidate_dir": str(candidate_dir),
        "locked_conditions": {key: base_m[key] for key in locked},
        "retrieval_audit": {"dataset_sha256": audit["dataset_sha256"], "metrics": metrics},
        "question_citation": {"baseline": citation_base, "candidate": citation_cand},
        "baseline_success": both + losses, "candidate_success": both + wins,
        "paired": {"both": both, "candidate_only": wins, "baseline_only": losses, "neither": neither},
        "baseline_timeouts": base_timeouts, "candidate_timeouts": cand_timeouts,
        "baseline_p95_ms": base_p95, "candidate_p95_ms": cand_p95,
        "gates": gates, "promote": all(gates.values()), "transitions": transitions,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in ("baseline_success", "candidate_success", "gates", "promote")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
