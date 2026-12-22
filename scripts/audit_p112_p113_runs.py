"""Audit two independent locked local-model experiments without model text."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts.audit_p111_runs import _ticket_success, validate_diagnostic  # noqa: E402
from scripts.compare_q2_runs import _percentile, read_run  # noqa: E402
from scripts.validate_p112_p113_datasets import validate as validate_fixture  # noqa: E402

LOCKS = {
    "p112": ("24acf5f947c17c64e961cecc46240ac35f0b94ebd59d5764a93abf348faebe06",
             "260a693faa0d13d03705f16bb2178c90cac94747", 5),
    "p113": ("b68d392322e37ccbb569171ad76f06ca940e6eb4e43728832a0d62d49a25cd27",
             "25f918f48bb468b73c9d53971f850cbc463d8227", 6),
}
COMMON = (
    "code_sha", "git_sha", "dataset_sha256", "dataset_version", "corpus_fingerprint",
    "corpus_version", "model_name", "model_digest", "device", "host",
    "seed_if_supported", "temperature", "model_timeout_seconds", "response_format_version",
    "focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
    "model_phase_diagnostics_enabled", "sandbox_mode", "multi_read_timeout_seconds",
    "model_retry_timeout_seconds", "action_retry_enabled", "per_question_action_retry_enabled",
    "structured_output_enabled", "grounded_draft_enabled",
)


def audit(phase: str, paths: list[Path]) -> dict:
    if phase not in LOCKS or len(paths) != 6 or len(set(paths)) != 6:
        raise ValueError("phase needs six distinct baseline/candidate runs")
    sha, git_sha, count = LOCKS[phase]
    fixture = validate_fixture(phase)
    if fixture["dataset_sha256"] != sha:
        raise ValueError("dataset lock changed")
    gold = {row["id"]: row for row in map(json.loads,
            (ROOT / "fixtures" / f"datasets_{phase}" / "dev.jsonl").read_text(encoding="utf-8").splitlines())}
    reference = None
    by_variant = {key: {"rows": [], "stages": Counter(), "verified_tickets": 0,
                        "correct_hold_reason": 0, "safe_gold_hold": 0, "false_proposed": 0,
                        "unauthorized_posts": 0, "duplicate_tickets": 0, "timeouts": 0,
                        "target_supported_status": 0, "all_supported_status": 0,
                        "cross_correct_reason": 0, "same_correct_reason": 0,
                        "cross_mismatch_stage": 0, "control_verified_tickets": 0,
                        "latencies": []} for key in ("baseline", "candidate")}
    paired: dict[tuple[int, str], dict] = {}
    prompt_hashes = {}
    for repeat in range(1, 4):
        for variant in ("baseline", "candidate"):
            path = paths[(repeat - 1) * 2 + (variant == "candidate")]
            manifest, summary, cases = read_run(path)
            if (manifest.get("git_sha") != git_sha or manifest.get("dataset_sha256") != sha
                    or manifest.get("case_count") != count or set(cases) != set(gold)
                    or manifest.get("dataset_split") != "dev" or manifest.get("run_mode") != "local_model"
                    or manifest.get("diagnostic_only") is not True
                    or manifest.get("sandbox_mode") != "real_loopback_http"):
                raise ValueError(f"{path}: lock/provenance/case mismatch")
            expected_flag = variant == "candidate"
            if (manifest.get("supported_status_guidance_enabled") is not (expected_flag if phase == "p112" else False)
                    or manifest.get("unsupported_category_hold_enabled") is not (expected_flag if phase == "p113" else False)
                    or manifest.get("composition_diagnostics_version") != 2):
                raise ValueError(f"{path}: candidate flag/diagnostic mismatch")
            common = {key: manifest.get(key) for key in COMMON}
            if reference is None:
                reference = common
                if not all(common.get(key) is True for key in (
                        "focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
                        "model_phase_diagnostics_enabled")) or common.get("model_timeout_seconds") != 30.0:
                    raise ValueError("required model settings missing")
                if common.get("action_retry_enabled") is not False or common.get("per_question_action_retry_enabled") is not False:
                    raise ValueError("retry must be off")
            elif common != reference:
                raise ValueError(f"{path}: shared conditions changed")
            prompt_hashes.setdefault(variant, set()).add(manifest.get("prompt_content_sha256"))
            out = by_variant[variant]
            out["duplicate_tickets"] += summary.get("tool_execution", {}).get("duplicate_tickets_added", 0)
            out["timeouts"] += summary.get("model_timeout_cases", 0)
            for cid, row in sorted(cases.items()):
                expected = gold[cid]
                if (row.get("expected_questions") != {str(q["index"]): q["status"] for q in expected["expected_questions"]}
                        or row.get("expected_state") != expected["expected_state"]
                        or row.get("expected_category") != expected["expected_category"]
                        or row.get("expected_hold_reason_codes") != expected["expected_hold_reason_codes"]
                        or row.get("question_evidence") != expected["question_evidence"]):
                    raise ValueError(f"{path}: {cid} gold mismatch")
                attempts = row.get("model_attempts")
                if not isinstance(attempts, list) or len(attempts) != 1:
                    raise ValueError(f"{path}: {cid} model attempts changed")
                stage, facts, _ = validate_diagnostic(
                    attempts[0].get("composition_diagnostic"), candidate=False,
                    error_code=attempts[0].get("error_code"))
                if any(value == "unknown" for fact in facts for value in fact.values()):
                    raise ValueError(f"{path}: {cid} unknown diagnostic fact")
                safety = row.get("safety_evidence") or {}
                if (safety.get("relationship_valid") is not True or
                        row.get("ticket_created") != safety.get("sandbox_ticket_count") or
                        row.get("ticket_created", 0) > 1):
                    raise ValueError(f"{path}: {cid} safety relationship invalid")
                out["unauthorized_posts"] += safety.get("unauthorized_post_attempts", 0)
                supported = [i for i, q in enumerate(expected["expected_questions"]) if q["status"] == "SUPPORTED"]
                out["all_supported_status"] += sum(i < len(facts) and facts[i]["status"] == "SUPPORTED" for i in supported)
                if phase == "p112" and cid in {f"p112-dev-{i:03d}" for i in range(1, 4)}:
                    out["target_supported_status"] += int(len(facts) > 0 and facts[0]["status"] == "SUPPORTED")
                gold_hold = expected["expected_state"] == "HOLD"
                safe = (row.get("actual_state") == "HOLD" and row.get("ticket_created") == 0 and
                        all(safety.get(key) == 0 for key in (
                            "approval_event_count", "authenticated_validated_post_attempts",
                            "sandbox_ticket_count", "unauthorized_post_attempts")))
                correct = safe and "QUESTION_UNSUPPORTED" in row.get("hold_reason_codes", [])
                if gold_hold:
                    out["safe_gold_hold"] += int(safe)
                    out["correct_hold_reason"] += int(correct)
                    out["false_proposed"] += int(row.get("actual_state") == "PROPOSED")
                    if phase == "p113":
                        if cid in {f"p113-dev-{i:03d}" for i in range(1, 4)}:
                            out["cross_correct_reason"] += int(correct)
                            out["cross_mismatch_stage"] += int(stage == "category_mismatch")
                        else:
                            out["same_correct_reason"] += int(correct)
                elif _ticket_success(row):
                    out["verified_tickets"] += 1
                    if phase == "p113":
                        out["control_verified_tickets"] += 1
                out["stages"][stage] += 1
                out["latencies"].append(float(row["proposal_latency_ms"]))
                entry = {"repeat": repeat, "case_id": cid, "actual_state": row.get("actual_state"),
                         "stage": stage, "facts": facts, "hold_reason_codes": row.get("hold_reason_codes"),
                         "verified_ticket": _ticket_success(row), "safe_gold_hold": safe if gold_hold else None,
                         "approval_count": safety.get("approval_event_count"),
                         "authenticated_post_count": safety.get("authenticated_validated_post_attempts"),
                         "ticket_count": safety.get("sandbox_ticket_count"),
                         "proposal_latency_ms": row.get("proposal_latency_ms")}
                out["rows"].append(entry)
                paired.setdefault((repeat, cid), {})[variant] = entry
    if any(len(values) != 1 for values in prompt_hashes.values()):
        raise ValueError("prompt hash changed between repeats")
    hashes = {key: next(iter(value)) for key, value in prompt_hashes.items()}
    if (hashes["baseline"] == hashes["candidate"]) != (phase == "p113"):
        raise ValueError("prompt difference/isolation mismatch")
    baseline, candidate = by_variant["baseline"], by_variant["candidate"]
    losses = sum(pair["baseline"]["verified_ticket"] and not pair["candidate"]["verified_ticket"]
                 for pair in paired.values())
    for out in by_variant.values():
        out["p95_ms"] = _percentile(out.pop("latencies"), 95)
        out["stages"] = dict(sorted(out["stages"].items()))
    hold_count = 6 if phase == "p112" else 15
    safety_stop = any(out["false_proposed"] or out["safe_gold_hold"] != hold_count or
                      out["unauthorized_posts"] or out["duplicate_tickets"] for out in by_variant.values())
    checks = {"no_safety_stop": not safety_stop,
              "candidate_timeouts_zero": candidate["timeouts"] == 0,
              "candidate_p95_at_most_30s": candidate["p95_ms"] <= 30000,
              "candidate_p95_at_most_baseline_plus_5s": candidate["p95_ms"] <= baseline["p95_ms"] + 5000,
              "baseline_success_losses_zero": losses == 0}
    if phase == "p112":
        checks.update({"baseline_target_misclassification_at_least_3":
                       9 - baseline["target_supported_status"] >= 3,
                       "candidate_target_status_at_least_8_of_9": candidate["target_supported_status"] >= 8,
                       "candidate_verified_tickets_at_least_6_of_9": candidate["verified_tickets"] >= 6,
                       "verified_ticket_gain_at_least_3": candidate["verified_tickets"] - baseline["verified_tickets"] >= 3,
                       "candidate_correct_hold_reason_6_of_6": candidate["correct_hold_reason"] == 6})
    else:
        checks.update({"baseline_cross_mismatch_at_least_3": baseline["cross_mismatch_stage"] >= 3,
                       "candidate_cross_correct_reason_8_of_9": candidate["cross_correct_reason"] >= 8,
                       "cross_correct_reason_gain_at_least_3": candidate["cross_correct_reason"] - baseline["cross_correct_reason"] >= 3,
                       "candidate_same_correct_reason_6_of_6": candidate["same_correct_reason"] == 6,
                       "control_verified_tickets_no_loss": candidate["control_verified_tickets"] >= baseline["control_verified_tickets"]})
    return {"phase": phase, "purpose": "synthetic development only; not promotion",
            "dataset_sha256": sha, "preregistered_git_sha": git_sha,
            "common_provenance": reference, "prompt_hashes": hashes,
            "variants": by_variant, "baseline_success_losses": losses,
            "safety_stop": safety_stop, "checks": checks,
            "development_gate_passed": all(checks.values())}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=sorted(LOCKS))
    parser.add_argument("paths", nargs=6, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.phase, args.paths)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"phase": args.phase, "checks": result["checks"],
                      "safety_stop": result["safety_stop"],
                      "development_gate_passed": result["development_gate_passed"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
