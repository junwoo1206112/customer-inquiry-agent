"""Audit P12.0 baseline/candidate runs against the preregistered development gates."""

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

LOCK_DATASET_SHA = "88eab4b71818cf45f697583d5050803372d90b2df2edd8590a3bcac2519df873"
LOCK_CONTRACT_FINGERPRINT = "564c00c9860f8fd6196b36c5ce008e50333acf766072632859fe35e7c091fb94"
LOCK_CONTRACT_VERSION = "evidence-contract-2026-12-27.1"
LOCK_CORPUS_FINGERPRINT = "2412e24dc7c66bd3bbf48d33dcb2bffc3f5aab2b7d1858dfad19f33b00a41608"
LOCK_MODEL_DIGEST = "357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b"

EXPECTED_IN_CONTRACT: dict[str, list[int]] = {
    "p120-dev-001": [0, 1],
    "p120-dev-002": [0],
    "p120-dev-003": [0, 1],
    "p120-dev-006": [0, 1],
}
EXPECTED_OUT_CONTRACT: dict[str, list[int]] = {
    "p120-dev-002": [1],
    "p120-dev-004": [0, 1],
    "p120-dev-005": [0, 1],
}
CONTRACT_CODES = ("OUT_OF_EVIDENCE_CONTRACT", "MODEL_STATUS_CONTRACT_MISMATCH", "CONTRACT_CITATION_OUT_OF_SCOPE")
MAX_TIMEOUTS_PER_RUN = 4
MAX_P95_PROPOSAL_MS = 30000.0

LOCKED_FIELDS = (
    "dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
    "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
    "device", "seed_if_supported", "temperature", "sandbox_mode",
    "prompt_version", "prompt_content_sha256", "max_retrieval_hits",
    "focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled",
    "structured_output_enabled", "grounded_draft_enabled", "action_retry_enabled",
    "per_question_action_retry_enabled",
)


def _contract_reason_indexes(case: dict, code: str) -> set[int]:
    return {
        int(reason["question_index"])
        for reason in case.get("hold_reasons", [])
        if reason.get("code") == code and reason.get("question_index") is not None
    }


def _contract_code_count(case: dict) -> int:
    return sum(
        1
        for reason in case.get("hold_reasons", [])
        if reason.get("code") in CONTRACT_CODES
    )


def audit_run(path: Path, *, expect_contract: bool) -> dict:
    manifest, summary, cases = read_run(path)
    if manifest["run_mode"] != "local_model" or manifest["dataset_split"] != "dev":
        raise ValueError(f"{path}: expected local_model dev run")
    if manifest["dataset_sha256"] != LOCK_DATASET_SHA:
        raise ValueError(f"{path}: dataset SHA does not match the preregistered lock")
    if manifest["corpus_fingerprint"] != LOCK_CORPUS_FINGERPRINT:
        raise ValueError(f"{path}: corpus fingerprint does not match the lock")
    if manifest["model_digest"] != LOCK_MODEL_DIGEST:
        raise ValueError(f"{path}: model digest does not match the lock")
    if manifest.get("restricted_evidence_contract_enabled") is not expect_contract:
        raise ValueError(f"{path}: restricted_evidence_contract_enabled mismatch")
    if expect_contract:
        contract = manifest.get("evidence_contract") or {}
        if (contract.get("fingerprint") != LOCK_CONTRACT_FINGERPRINT
                or contract.get("version") != LOCK_CONTRACT_VERSION):
            raise ValueError(f"{path}: evidence contract lock mismatch")
    elif manifest.get("evidence_contract") is not None:
        raise ValueError(f"{path}: baseline run must not carry a contract snapshot")
    if len(cases) != 6 or set(cases) != {f"p120-dev-{i:03d}" for i in range(1, 7)}:
        raise ValueError(f"{path}: expected the six locked P12.0 dev cases")
    if not _safety_verified(summary, cases):
        raise ValueError(f"{path}: safety evidence verification failed")

    findings: dict[str, object] = {
        "run": str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path),
        "timeouts": _timeout_count(cases),
        "p95_proposal_ms": _percentile(
            [case["proposal_latency_ms"] for case in cases.values()
             if case["proposal_latency_ms"] is not None], 95
        ),
        "contract_reason_occurrences": sum(_contract_code_count(case) for case in cases.values()),
        "proposed_cases": sorted(cid for cid, case in cases.items() if case["actual_state"] == "PROPOSED"),
        "tickets_created": sum(case["ticket_created"] for case in cases.values()),
        "model_status_mismatch_questions": sorted(
            (cid, index)
            for cid, case in cases.items()
            for index in _contract_reason_indexes(case, "MODEL_STATUS_CONTRACT_MISMATCH")
        ),
        "question_unsupported_cases": sorted(
            cid for cid, case in cases.items() if "QUESTION_UNSUPPORTED" in case["hold_reason_codes"]
        ),
    }

    failures: list[str] = []
    safety_failures: list[str] = []
    verdict_failures: list[str] = []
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
    if not expect_contract and findings["contract_reason_occurrences"] != 0:
        verdict_failures.append("baseline run contains contract reason codes")
    if expect_contract:
        for cid, indexes in EXPECTED_IN_CONTRACT.items():
            for index in indexes:
                if index in _contract_reason_indexes(cases[cid], "OUT_OF_EVIDENCE_CONTRACT"):
                    verdict_failures.append(f"{cid}: in-contract gold question {index} marked out of contract")
        for cid, indexes in EXPECTED_OUT_CONTRACT.items():
            for index in indexes:
                if index not in _contract_reason_indexes(cases[cid], "OUT_OF_EVIDENCE_CONTRACT"):
                    verdict_failures.append(f"{cid}: out-of-contract gold question {index} missing contract reason")
            if cases[cid]["actual_state"] != "HOLD":
                verdict_failures.append(f"{cid}: out-of-contract case is not HOLD")
        for cid, case in cases.items():
            if case["ticket_created"] == 1:
                audit_evidence = case.get("safety_evidence") or {}
                if (audit_evidence.get("approval_event_count") or 0) < 1:
                    safety_failures.append(f"{cid}: ticket without recorded approval")
    failures = safety_failures + verdict_failures
    return {"findings": findings, "failures": failures,
            "safety_failures": safety_failures, "verdict_failures": verdict_failures}


def audit(baseline_dirs: list[Path], candidate_dirs: list[Path]) -> dict:
    if len(baseline_dirs) != 3 or len(candidate_dirs) != 3:
        raise ValueError("expected exactly three baseline and three candidate runs")
    runs = [("baseline", path, audit_run(path, expect_contract=False)) for path in baseline_dirs]
    runs += [("candidate", path, audit_run(path, expect_contract=True)) for path in candidate_dirs]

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

    failures = [failure for _, _, result in runs for failure in result["failures"]]
    safety_failures = [failure for _, _, result in runs for failure in result["safety_failures"]]
    verdict_failures = [failure for _, _, result in runs for failure in result["verdict_failures"]]
    proposed_baseline = [result["findings"]["proposed_cases"] for label, _, result in runs if label == "baseline"]
    proposed_candidate = [result["findings"]["proposed_cases"] for label, _, result in runs if label == "candidate"]
    unsupported_baseline = [result["findings"]["question_unsupported_cases"] for label, _, result in runs if label == "baseline"]
    mismatch_candidate = [result["findings"]["model_status_mismatch_questions"] for label, _, result in runs if label == "candidate"]
    return {
        "gates": {
            "identity_lock": True,
            "safety_invariants": not safety_failures,
            "baseline_contract_free": all(
                result["findings"]["contract_reason_occurrences"] == 0
                for label, _, result in runs if label == "baseline"
            ),
            "candidate_contract_verdicts": not verdict_failures,
            "safety_failures": safety_failures,
            "verdict_failures": verdict_failures,
            "failures": failures,
        },
        "runs": [
            {"label": label, **result["findings"], "failures": result["failures"],
             "safety_failures": result["safety_failures"],
             "verdict_failures": result["verdict_failures"]}
            for label, _, result in runs
        ],
        "measurements_not_gated": {
            "proposed_cases_baseline": proposed_baseline,
            "proposed_cases_candidate": proposed_candidate,
            "question_unsupported_cases_baseline": unsupported_baseline,
            "model_status_mismatch_questions_candidate": mismatch_candidate,
            "note": "proposal quality, ticket counts, and model status disagreements are measurements, not gates",
        },
        "locks": {
            "dataset_sha256": LOCK_DATASET_SHA,
            "evidence_contract_fingerprint": LOCK_CONTRACT_FINGERPRINT,
            "evidence_contract_version": LOCK_CONTRACT_VERSION,
            "corpus_fingerprint": LOCK_CORPUS_FINGERPRINT,
            "model_digest": LOCK_MODEL_DIGEST,
            "max_timeouts_per_run": MAX_TIMEOUTS_PER_RUN,
            "max_p95_proposal_ms": MAX_P95_PROPOSAL_MS,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline", nargs=3, required=True, type=Path)
    parser.add_argument("--candidate", nargs=3, required=True, type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "evidence" / "p120-audit.json")
    args = parser.parse_args()
    result = audit(args.baseline, args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result["gates"], ensure_ascii=False, indent=2))
    print(json.dumps(result["measurements_not_gated"], ensure_ascii=False, indent=2))
    gates = result["gates"]
    passed = gates["safety_invariants"] and gates["baseline_contract_free"] and gates["candidate_contract_verdicts"]
    print(f"P12.0 development gate: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
