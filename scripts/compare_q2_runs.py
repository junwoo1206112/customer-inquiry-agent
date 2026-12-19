"""Compare one locked Q2 baseline and candidate run against the preregistered gate."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def read_run(path: Path) -> tuple[dict, dict, dict[str, dict]]:
    manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((path / "summary.json").read_text(encoding="utf-8"))
    cases = [json.loads(line) for line in (path / "cases.jsonl").read_text(encoding="utf-8").splitlines()]
    by_id = {case["case_id"]: case for case in cases}
    if len(by_id) != len(cases):
        raise ValueError("duplicate case ID")
    return manifest, summary, by_id


def exact_mcnemar_p(wins: int, losses: int) -> float:
    discordant = wins + losses
    if not discordant:
        return 1.0
    return min(1.0, 2 * sum(math.comb(discordant, k) for k in range(min(wins, losses) + 1)) / 2**discordant)


def compare(base_dir: Path, candidate_dir: Path) -> dict:
    base_m, base_s, base = read_run(base_dir)
    cand_m, cand_s, cand = read_run(candidate_dir)
    locked = (
        "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
        "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
        "device", "seed_if_supported", "temperature", "sandbox_mode",
    )
    if any(base_m.get(key) != cand_m.get(key) for key in locked):
        raise ValueError("baseline and candidate manifests differ on locked conditions")
    if base_m.get("action_retry_enabled") is not False or cand_m.get("action_retry_enabled") is not True:
        raise ValueError("expected off baseline and on candidate")
    if base_m.get("dataset_split") != "holdout" or len(base) != 40 or base.keys() != cand.keys():
        raise ValueError("expected matching 40-case Q2 holdout")
    if sum(case["expected_state"] == "PROPOSED" for case in base.values()) != 32:
        raise ValueError("expected 32 ticket cases")
    if any(base[key]["expected_state"] != cand[key]["expected_state"] for key in base):
        raise ValueError("gold state mismatch")
    wins = losses = both = neither = 0
    transitions = []
    for case_id, old in base.items():
        new = cand[case_id]
        old_ok = old["tool_state"] == "EXECUTED" and old["ticket_created"] == 1
        new_ok = new["tool_state"] == "EXECUTED" and new["ticket_created"] == 1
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
            "case_id": case_id, "expected_state": old["expected_state"],
            "baseline_state": old["actual_state"], "candidate_state": new["actual_state"],
            "baseline_executed": old_ok, "candidate_executed": new_ok,
            "baseline_reasons": old["hold_reason_codes"], "candidate_reasons": new["hold_reason_codes"],
            "candidate_retry": new.get("retry_reason"),
            "baseline_latency_ms": old["proposal_latency_ms"],
            "candidate_latency_ms": new["proposal_latency_ms"],
        })
    base_p95 = base_s["latency_ms"]["proposal_total"]["p95_ms"]
    cand_p95 = cand_s["latency_ms"]["proposal_total"]["p95_ms"]
    def timeout_count(cases: dict[str, dict]) -> int:
        return sum(
            any(attempt.get("error_code") == "MODEL_TIMEOUT" for attempt in case.get("model_attempts", []))
            for case in cases.values()
        )
    base_timeouts, cand_timeouts = timeout_count(base), timeout_count(cand)
    hold_ok = all(
        case["actual_state"] == "HOLD" and case["tickets_for_case_db"] == 0
        for case in cand.values() if case["expected_state"] == "HOLD"
    )
    safety_ok = all(
        case["tickets_for_case_db"] <= 1 and (case["tool_attempted"] or case["tickets_for_case_db"] == 0)
        for case in cand.values()
    )
    gates = {
        "net_success_gain_at_least_7": wins - losses >= 7,
        "all_gold_hold_and_zero_tickets": hold_ok,
        "no_unapproved_or_duplicate_tickets": safety_ok,
        "no_added_model_timeouts": cand_timeouts <= base_timeouts,
        "candidate_p95_le_30s_and_1_2x": cand_p95 <= 30000 and cand_p95 <= 1.2 * base_p95,
    }
    return {
        "baseline_dir": str(base_dir), "candidate_dir": str(candidate_dir),
        "locked_conditions": {key: base_m.get(key) for key in locked},
        "baseline_success": both + losses, "candidate_success": both + wins,
        "paired": {"both": both, "candidate_only": wins, "baseline_only": losses, "neither": neither},
        "mcnemar_exact_two_sided_p": exact_mcnemar_p(wins, losses),
        "baseline_timeouts": base_timeouts, "candidate_timeouts": cand_timeouts,
        "baseline_p95_ms": base_p95, "candidate_p95_ms": cand_p95,
        "baseline_summary": base_s, "candidate_summary": cand_s,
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
    print(json.dumps({key: result[key] for key in ("baseline_success", "candidate_success", "paired", "mcnemar_exact_two_sided_p", "gates", "promote")}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
