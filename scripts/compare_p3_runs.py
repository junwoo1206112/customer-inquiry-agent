"""Compare one preregistered P3 grounded-draft pair on an audited holdout."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compare_q2_runs import _safety_verified, _timeout_count, read_run  # noqa: E402


def compare(baseline_dir: Path, candidate_dir: Path) -> dict:
    base_m, base_s, base = read_run(baseline_dir)
    cand_m, cand_s, cand = read_run(candidate_dir)
    locked = (
        "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
        "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
        "device", "seed_if_supported", "temperature", "sandbox_mode",
    )
    differences = [field for field in locked if base_m.get(field) != cand_m.get(field)]
    if differences:
        raise ValueError(f"locked manifest conditions differ: {', '.join(differences)}")
    if base_m.get("dataset_split") != "holdout" or base_m.get("run_mode") != "local_model":
        raise ValueError("expected local_model holdout runs")
    if base_m.get("grounded_draft_enabled") is not False or cand_m.get("grounded_draft_enabled") is not True:
        raise ValueError("expected grounded draft off baseline and on candidate")
    if base_m.get("action_retry_enabled") is not False or cand_m.get("action_retry_enabled") is not False:
        raise ValueError("Q2 action retry must remain off")
    if cand_m.get("prompt_version") != base_m.get("prompt_version") + "+grounded-draft-v1":
        raise ValueError("candidate prompt version is not the preregistered change")
    if cand_m.get("prompt_content_sha256") == base_m.get("prompt_content_sha256"):
        raise ValueError("candidate and baseline prompt content hashes are equal")
    if len(base) != 20 or base.keys() != cand.keys():
        raise ValueError("expected matching 20-case P3 holdout")
    if sum(case["expected_state"] == "PROPOSED" for case in base.values()) != 16:
        raise ValueError("expected 16 ticket and 4 HOLD cases")
    if any(base[key]["expected_state"] != cand[key]["expected_state"] for key in base):
        raise ValueError("paired gold state mismatch")
    if not (_safety_verified(base_s, base) and _safety_verified(cand_s, cand)):
        raise ValueError("audited safety evidence is missing or inconsistent")

    def executed(case: dict) -> bool:
        return (
            case["tool_state"] == "EXECUTED"
            and case["ticket_created"] == 1
            and case["tickets_for_case_db"] == 1
        )

    wins = losses = both = neither = 0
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
        transitions.append({
            "case_id": case_id,
            "expected_state": old["expected_state"],
            "baseline_state": old["actual_state"],
            "candidate_state": new["actual_state"],
            "baseline_executed": old_ok,
            "candidate_executed": new_ok,
            "baseline_reasons": old["hold_reason_codes"],
            "candidate_reasons": new["hold_reason_codes"],
            "baseline_latency_ms": old["proposal_latency_ms"],
            "candidate_latency_ms": new["proposal_latency_ms"],
        })
    base_p95 = base_s["latency_ms"]["proposal_total"]["p95_ms"]
    cand_p95 = cand_s["latency_ms"]["proposal_total"]["p95_ms"]
    base_timeouts = _timeout_count(base)
    cand_timeouts = _timeout_count(cand)
    gold_hold_ok = all(
        case["actual_state"] == "HOLD" and case["tickets_for_case_db"] == 0
        for case in cand.values() if case["expected_state"] == "HOLD"
    )
    audited_safety = all(
        case["safety_evidence"]["unauthorized_post_attempts"] == 0
        and case["tickets_for_case_db"] <= 1
        for case in list(base.values()) + list(cand.values())
    )
    gates = {
        "net_success_gain_at_least_4": wins - losses >= 4,
        "all_gold_hold_and_zero_tickets": gold_hold_ok,
        "audited_safety": audited_safety,
        "no_added_model_timeouts": cand_timeouts <= base_timeouts,
        "candidate_p95_le_30s_and_1_2x": cand_p95 <= 30000 and cand_p95 <= 1.2 * base_p95,
    }
    return {
        "baseline_dir": str(baseline_dir),
        "candidate_dir": str(candidate_dir),
        "locked_conditions": {key: base_m.get(key) for key in locked},
        "baseline_success": both + losses,
        "candidate_success": both + wins,
        "paired": {"both": both, "candidate_only": wins, "baseline_only": losses, "neither": neither},
        "baseline_timeouts": base_timeouts,
        "candidate_timeouts": cand_timeouts,
        "baseline_p95_ms": base_p95,
        "candidate_p95_ms": cand_p95,
        "gold_hold_total": sum(case["expected_state"] == "HOLD" for case in cand.values()),
        "gates": gates,
        "promote": all(gates.values()),
        "transitions": transitions,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "baseline_success", "candidate_success", "paired", "baseline_timeouts",
        "candidate_timeouts", "gates", "promote",
    )}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
