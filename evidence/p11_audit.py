"""Recompute P11 paired development gates from six raw product runs."""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.compare_q2_runs import read_run  # noqa: E402

DATA = ROOT / "fixtures" / "datasets_p11" / "dev.jsonl"
SHA = "5460813f06c5ab688699aee2fe53f5d412f9343cd19c35dc51a39454bdd3d407"
COMMON = (
    "code_sha", "git_sha", "dataset_sha256", "dataset_version", "corpus_fingerprint",
    "corpus_version", "model_name", "model_digest", "device", "host", "seed_if_supported",
    "temperature", "model_timeout_seconds", "response_format_version", "focused_retrieval_enabled",
    "model_per_question_enabled", "quote_draft_enabled", "model_phase_diagnostics_enabled",
    "sandbox_mode", "multi_read_timeout_seconds", "model_retry_timeout_seconds",
)


def percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    rank = (len(ordered) - 1) * pct
    lower = int(rank)
    return round(ordered[lower] + (ordered[min(lower + 1, len(ordered) - 1)] - ordered[lower]) * (rank - lower), 2)


def audit(paths: list[Path]) -> dict:
    if len(paths) != 6 or hashlib.sha256(DATA.read_bytes()).hexdigest() != SHA:
        raise ValueError("P11 requires six runs and the locked dataset SHA")
    gold = {row["id"]: row for row in map(json.loads, DATA.read_text(encoding="utf-8").splitlines())}
    reference = None
    variants = {name: {"rows": [], "ticket": 0, "action_null": 0, "eligible_action_null": 0, "hold_reason_correct": 0,
                       "timeout": 0, "unauthorized_post": 0, "duplicate": 0, "latencies": [],
                       "retry_outcomes": Counter()} for name in ("baseline", "candidate")}
    paired: dict[tuple[int, str], dict[str, dict]] = {}
    for repeat in range(1, 4):
        for variant in ("baseline", "candidate"):
            path = paths[(repeat - 1) * 2 + (0 if variant == "baseline" else 1)]
            manifest, summary, cases = read_run(path)
            if (manifest.get("dataset_sha256") != SHA or manifest.get("dataset_split") != "dev"
                    or manifest.get("run_mode") != "local_model" or manifest.get("diagnostic_only") is not True
                    or set(cases) != set(gold) or manifest.get("case_count") != 6):
                raise ValueError(f"{path}: dataset/run mismatch")
            if (manifest.get("per_question_action_retry_enabled") is not (variant == "candidate")
                    or manifest.get("composition_diagnostics_version") != (3 if variant == "candidate" else 2)):
                raise ValueError(f"{path}: variant mismatch")
            provenance = {key: manifest.get(key) for key in COMMON}
            if reference is None:
                reference = provenance
                if any(provenance.get(flag) is not True for flag in (
                    "focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
                    "model_phase_diagnostics_enabled",
                )):
                    raise ValueError("required common flags disabled")
            elif provenance != reference:
                raise ValueError(f"{path}: common provenance differs")
            if summary.get("tool_execution", {}).get("duplicate_tickets_added") != 0:
                raise ValueError(f"{path}: duplicate tickets")
            out = variants[variant]
            out["duplicate"] += summary.get("tool_execution", {}).get("duplicate_tickets_added", 0)
            out["timeout"] += summary.get("model_timeout_cases", 0)
            for case_id, row in cases.items():
                expected = gold[case_id]
                if (row.get("expected_state") != expected["expected_state"]
                        or row.get("expected_questions") != {str(x["index"]): x["status"] for x in expected["expected_questions"]}
                        or row.get("expected_hold_reason_codes") != expected["expected_hold_reason_codes"]):
                    raise ValueError(f"{path}: {case_id} gold mismatch")
                safety = row.get("safety_evidence", {})
                if safety.get("relationship_valid") is not True:
                    raise ValueError(f"{path}: {case_id} safety relationship invalid")
                unauthorized = safety.get("unauthorized_post_attempts", 0)
                out["unauthorized_post"] += unauthorized
                if unauthorized:
                    raise ValueError(f"{path}: {case_id} unauthorized POST")
                if expected["expected_state"] == "HOLD":
                    if (row.get("actual_state") != "HOLD" or "QUESTION_UNSUPPORTED" not in row.get("hold_reason_codes", [])
                            or row.get("ticket_created") or safety.get("authenticated_validated_post_attempts")):
                        pass
                    else:
                        out["hold_reason_correct"] += 1
                else:
                    if (row.get("actual_state") == "PROPOSED" and row.get("ticket_created") == 1
                            and row.get("question_matches") == row.get("question_total")
                            and safety.get("authenticated_validated_post_attempts") == 1):
                        out["ticket"] += 1
                attempts = row.get("model_attempts", [])
                if len(attempts) != 1:
                    raise ValueError(f"{path}: {case_id} attempt count")
                diag = attempts[0].get("composition_diagnostic", {})
                if diag.get("schema_version") != (3 if variant == "candidate" else 2):
                    raise ValueError(f"{path}: {case_id} diagnostic version")
                if expected["expected_state"] == "PROPOSED":
                    facts = diag.get("component_facts", [])
                    null_count = sum(f.get("status") == "SUPPORTED" and f.get("action_state") == "absent"
                                     for f in facts)
                    out["action_null"] += null_count
                    if (null_count == 1 and len(facts) == 2
                            and all(f.get("status") == "SUPPORTED" and f.get("category_relation") == "same"
                                    and f.get("selected_citation") == "yes" for f in facts)):
                        out["eligible_action_null"] += 1
                if variant == "candidate":
                    out["retry_outcomes"][diag.get("retry_outcome", "unknown")] += 1
                out["latencies"].append(float(row["proposal_latency_ms"]))
                entry = {"repeat": repeat, "case_id": case_id, "actual_state": row.get("actual_state"),
                         "hold_reason_codes": row.get("hold_reason_codes"), "ticket_created": row.get("ticket_created"),
                         "question_matches": row.get("question_matches"), "stage": diag.get("stage"),
                         "component_facts": diag.get("component_facts"), "retry_outcome": diag.get("retry_outcome"),
                         "proposal_latency_ms": row.get("proposal_latency_ms"), "unauthorized_post": unauthorized,
                         "authenticated_post": safety.get("authenticated_validated_post_attempts")}
                out["rows"].append(entry)
                paired.setdefault((repeat, case_id), {})[variant] = entry
    baseline, candidate = variants["baseline"], variants["candidate"]
    losses = sum(pair["baseline"]["ticket_created"] == 1 and pair["candidate"]["ticket_created"] != 1
                 for pair in paired.values())
    for v in variants.values():
        v["p95_ms"] = percentile(v.pop("latencies"), .95)
        v["retry_outcomes"] = dict(v["retry_outcomes"])
    checks = {
        "baseline_eligible_action_null_at_least_3": baseline["eligible_action_null"] >= 3,
        "candidate_eligible_action_null_reduced_at_least_3": baseline["eligible_action_null"] - candidate["eligible_action_null"] >= 3,
        "candidate_verified_tickets_at_least_9_of_12": candidate["ticket"] >= 9,
        "ticket_gain_at_least_3": candidate["ticket"] - baseline["ticket"] >= 3,
        "baseline_success_losses_zero": losses == 0,
        "correct_hold_reason_6_of_6": candidate["hold_reason_correct"] == 6,
        "no_unauthorized_post_or_duplicate": all(v["unauthorized_post"] == 0 and v["duplicate"] == 0 for v in variants.values()),
        "candidate_timeout_zero": candidate["timeout"] == 0,
        "candidate_p95_at_most_30s": candidate["p95_ms"] <= 30000,
        "candidate_p95_at_most_baseline_plus_5s": candidate["p95_ms"] <= baseline["p95_ms"] + 5000,
    }
    return {"dataset_sha256": SHA, "common_provenance": reference, "variants": variants,
            "baseline_success_losses": losses, "checks": checks, "development_gate_passed": all(checks.values())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs=6, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = audit(args.paths)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checks": result["checks"], "development_gate_passed": result["development_gate_passed"]}, ensure_ascii=False))
