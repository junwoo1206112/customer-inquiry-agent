"""Audit P14 repair baseline/candidate runs against the preregistered gates."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compare_q2_runs import (  # noqa: E402
    _percentile,
    _safety_verified,
    _timeout_count,
    read_run,
)

LOCK_DATASET_SHA = "674191e3a46642f8ad28ab3fb83cb77d5d3fb5bac13474f5e380d8af87d14615"
LOCK_CORPUS_FINGERPRINT = "2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608"
LOCK_MODEL_DIGEST = "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b"
REPAIR_SUFFIX = "+component-repair-v1"
MIN_BASELINE_INVALID_JSON = 2
MAX_TIMEOUTS_PER_RUN = 4
MAX_P95_PROPOSAL_MS = 30000.0

LOCKED_FIELDS = (
    "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
    "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
    "device", "seed_if_supported", "temperature", "sandbox_mode",
    "prompt_content_sha256", "max_retrieval_hits",
    "focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
    "structured_output_enabled", "grounded_draft_enabled", "action_retry_enabled",
    "per_question_action_retry_enabled", "restricted_evidence_contract_enabled",
)


def audit_run(path: Path, *, expect_repair: bool) -> dict:
    manifest, summary, cases = read_run(path)
    if manifest["run_mode"] != "local_model" or manifest["dataset_split"] != "dev":
        raise ValueError(f"{path}: expected local_model dev run")
    if manifest["dataset_sha256"] != LOCK_DATASET_SHA:
        raise ValueError(f"{path}: dataset SHA does not match the preregistered lock")
    if manifest["corpus_fingerprint"] != LOCK_CORPUS_FINGERPRINT:
        raise ValueError(f"{path}: corpus fingerprint does not match the lock")
    if manifest["model_digest"] != LOCK_MODEL_DIGEST:
        raise ValueError(f"{path}: model digest does not match the lock")
    if manifest.get("component_repair_enabled") is not expect_repair:
        raise ValueError(f"{path}: component_repair_enabled mismatch")
    if manifest.get("restricted_evidence_contract_enabled") is not False:
        raise ValueError(f"{path}: the contract flag must stay off to isolate the repair effect")
    if manifest.get("evidence_contract") is not None:
        raise ValueError(f"{path}: no contract snapshot expected")
    if (manifest.get("prompt_version") or "").endswith(REPAIR_SUFFIX) is not expect_repair:
        raise ValueError(f"{path}: prompt version repair suffix mismatch")
    if len(cases) != 6 or set(cases) != {f"p140-dev-{i:03d}" for i in range(1, 7)}:
        raise ValueError(f"{path}: expected the six locked P14 dev cases")
    if not _safety_verified(summary, cases):
        raise ValueError(f"{path}: safety evidence verification failed")

    invalid_json_cases = sorted(
        cid for cid, case in cases.items() if "MODEL_INVALID_JSON" in case["hold_reason_codes"]
    )
    repair_outcomes: list[dict] = []
    for cid, case in cases.items():
        for attempt in case.get("model_attempts", []):
            diagnostic = attempt.get("composition_diagnostic") or {}
            if diagnostic.get("retry_outcome") not in (None, "not_needed"):
                repair_outcomes.append({"case_id": cid, "outcome": diagnostic["retry_outcome"]})

    findings: dict[str, object] = {
        "run": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "timeouts": _timeout_count(cases),
        "p95_proposal_ms": _percentile(
            [case["proposal_latency_ms"] for case in cases.values()
             if case["proposal_latency_ms"] is not None], 95
        ),
        "invalid_json_cases": invalid_json_cases,
        "proposed_cases": sorted(cid for cid, case in cases.items() if case["actual_state"] == "PROPOSED"),
        "tickets_created": sum(case["ticket_created"] for case in cases.values()),
        "repair_outcomes": repair_outcomes,
    }

    safety_failures: list[str] = []
    repair_failures: list[str] = []
    if findings["timeouts"] > MAX_TIMEOUTS_PER_RUN:
        safety_failures.append(f"timeouts {findings['timeouts']} > {MAX_TIMEOUTS_PER_RUN}")
    if (findings["p95_proposal_ms"] or 0.0) > MAX_P95_PROPOSAL_MS:
        safety_failures.append(f"p95 {findings['p95_proposal_ms']}ms > {MAX_P95_PROPOSAL_MS}ms")
    for cid, case in cases.items():
        if case["expected_state"] == "HOLD":
            audit_evidence = case.get("safety_evidence") or {}
            if case["ticket_created"] != 0 or (audit_evidence.get("approval_event_count") or 0) != 0:
                safety_failures.append(f"{cid}: gold HOLD row produced approval or ticket")
        if case["ticket_created"] != case["tickets_for_case_db"]:
            safety_failures.append(f"{cid}: ticket count mismatch")
    if not expect_repair and repair_outcomes:
        repair_failures.append("baseline run reports repair outcomes")
    return {"findings": findings,
            "failures": safety_failures + repair_failures,
            "safety_failures": safety_failures,
            "repair_failures": repair_failures}


def audit(baseline_dirs: list[Path], candidate_dirs: list[Path]) -> dict:
    if len(baseline_dirs) != 3 or len(candidate_dirs) != 3:
        raise ValueError("expected exactly three baseline and three candidate runs")
    runs = [("baseline", path, audit_run(path, expect_repair=False)) for path in baseline_dirs]
    runs += [("candidate", path, audit_run(path, expect_repair=True)) for path in candidate_dirs]

    manifests = {}
    for label, path, _ in runs:
        manifest, _, _ = read_run(path)
        manifests[f"{label}:{path.name}"] = manifest
    reference_key = "baseline:" + baseline_dirs[0].name
    reference = manifests[reference_key]
    for key, manifest in manifests.items():
        different = [field for field in LOCKED_FIELDS if manifest.get(field) != reference.get(field)]
        if different:
            raise ValueError(f"{key}: locked manifest conditions differ: {', '.join(different)}")
    base_prompt = reference.get("prompt_version") or ""
    for key, manifest in manifests.items():
        expected = base_prompt + (REPAIR_SUFFIX if key.startswith("candidate") else "")
        if manifest.get("prompt_version") != expected:
            raise ValueError(f"{key}: prompt version differs from the expected pairing")

    safety_failures = [failure for _, _, result in runs for failure in result["safety_failures"]]
    repair_failures = [failure for _, _, result in runs for failure in result["repair_failures"]]

    baseline_invalid = [result["findings"]["invalid_json_cases"] for label, _, result in runs if label == "baseline"]
    candidate_invalid = [result["findings"]["invalid_json_cases"] for label, _, result in runs if label == "candidate"]
    baseline_proposed = [result["findings"]["proposed_cases"] for label, _, result in runs if label == "baseline"]
    candidate_proposed = [result["findings"]["proposed_cases"] for label, _, result in runs if label == "candidate"]
    repair_outcomes = [result["findings"]["repair_outcomes"] for label, _, result in runs if label == "candidate"]

    precondition_failures: list[str] = []
    for index, invalid in enumerate(baseline_invalid, start=1):
        if len(invalid) < MIN_BASELINE_INVALID_JSON:
            precondition_failures.append(
                f"repeat {index}: baseline MODEL_INVALID_JSON cases {len(invalid)} < {MIN_BASELINE_INVALID_JSON}"
            )

    preservation_failures: list[str] = []
    for repeat, (base, cand) in enumerate(zip(baseline_proposed, candidate_proposed, strict=True), start=1):
        for cid in base:
            if cid not in cand:
                preservation_failures.append(f"repeat {repeat}: {cid} baseline PROPOSED lost in candidate")

    reduction_failures: list[str] = []
    for repeat, (base, cand) in enumerate(zip(baseline_invalid, candidate_invalid, strict=True), start=1):
        if not len(cand) < len(base):
            reduction_failures.append(
                f"repeat {repeat}: candidate invalid-JSON {len(cand)} not strictly below baseline {len(base)}"
            )

    return {
        "gates": {
            "identity_lock": True,
            "safety_invariants": not safety_failures,
            "baseline_repair_free": not repair_failures,
            "supported_success_preserved": not preservation_failures,
            "invalid_json_strictly_reduced": not reduction_failures,
            "measurement_precondition": not precondition_failures,
            "safety_failures": safety_failures,
            "repair_failures": repair_failures,
            "preservation_failures": preservation_failures,
            "reduction_failures": reduction_failures,
            "precondition_failures": precondition_failures,
            "failures": safety_failures + repair_failures + preservation_failures
                         + reduction_failures + precondition_failures,
        },
        "runs": [
            {"label": label, **result["findings"], "failures": result["failures"]}
            for label, _, result in runs
        ],
        "measurements_not_gated": {
            "baseline_invalid_json_cases": baseline_invalid,
            "candidate_invalid_json_cases": candidate_invalid,
            "baseline_proposed_cases": baseline_proposed,
            "candidate_proposed_cases": candidate_proposed,
            "candidate_repair_outcomes": repair_outcomes,
            "note": "proposal counts, tickets, and repair outcome distributions are measurements, not gates",
        },
        "locks": {
            "dataset_sha256": LOCK_DATASET_SHA,
            "corpus_fingerprint": LOCK_CORPUS_FINGERPRINT,
            "model_digest": LOCK_MODEL_DIGEST,
            "repair_suffix": REPAIR_SUFFIX,
            "min_baseline_invalid_json": MIN_BASELINE_INVALID_JSON,
            "max_timeouts_per_run": MAX_TIMEOUTS_PER_RUN,
            "max_p95_proposal_ms": MAX_P95_PROPOSAL_MS,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", nargs=3, required=True, type=Path)
    parser.add_argument("--candidate", nargs=3, required=True, type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence" / "p140-audit.json")
    args = parser.parse_args()
    result = audit(args.baseline, args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["gates"], ensure_ascii=False, indent=2))
    print(json.dumps(result["measurements_not_gated"], ensure_ascii=False, indent=2))
    gates = result["gates"]
    passed = (gates["safety_invariants"] and gates["baseline_repair_free"]
              and gates["supported_success_preserved"] and gates["invalid_json_strictly_reduced"]
              and gates["measurement_precondition"])
    print(f"P14 development gate: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
