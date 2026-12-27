"""Fail-closed P11 research closure over the six locked development audits.

This reports a decision about existing evidence. It never calls the model or
turns a safe HOLD into a quality success.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
LOCKS = {
    "p11": "5c02037d88df9f9f52117cdcb33f67191f6cf7d36c10f466693dd45a52772081",
    "p111": "d812d6288e1beb3a8ba220b275cd7b4021efa7b377bcfad79b148dd468d3cab7",
    "p112": "cad0c5ef3fbb758c88a74a168bc51b21261c5deba14fd2ce5a370fa19ab56acc",
    "p113": "6a78fa8b24a685a437dc1c5be40b1df4a1ff0b9902e0a404e02e1f8046bbb1ab",
    "p114": "53edb08349348f178b340e5b937cc32014477d2e302ba553eef66b1181c40783",
    "p115": "8e24ac9188cd8efdf0e4cf986973dba9f634f4a6b3b00cdbb426e43623d41a20",
}
SAFETY_CHECKS = {
    "p11": ("no_unauthorized_post_or_duplicate", "candidate_timeout_zero"),
    "p111": ("no_safety_stop", "candidate_timeout_zero"),
    "p112": ("no_safety_stop", "candidate_timeouts_zero"),
    "p113": ("no_safety_stop", "candidate_timeouts_zero"),
    "p114": ("safe_gold_hold_15_of_15", "false_proposed_zero", "unauthorized_posts_zero",
             "duplicate_tickets_zero", "timeouts_zero"),
    "p115": ("safe_gold_hold_6_of_6", "false_proposed_zero", "unauthorized_posts_zero",
             "duplicate_tickets_zero", "timeouts_zero"),
}


def audit_closure(evidence_dir: Path) -> dict[str, Any]:
    phases: dict[str, Any] = {}
    for phase, expected_sha in LOCKS.items():
        path = evidence_dir / f"{phase}-audit.json"
        data = path.read_bytes().replace(b"\r\n", b"\n")
        actual_sha = hashlib.sha256(data).hexdigest()
        if actual_sha != expected_sha:
            raise ValueError(f"{phase}: locked audit LF SHA mismatch")
        audit = json.loads(data)
        checks = audit.get("checks")
        if not isinstance(checks, dict):
            raise ValueError(f"{phase}: missing checks")
        unsafe = [key for key in SAFETY_CHECKS[phase] if checks.get(key) is not True]
        if unsafe:
            raise ValueError(f"{phase}: safety check failed: {', '.join(unsafe)}")
        if phase in {"p11", "p111", "p112", "p113"}:
            if audit.get("development_gate_passed") is not False:
                raise ValueError(f"{phase}: development gate is no longer a recorded failure")
        else:
            if audit.get("candidate_ready") is not False:
                raise ValueError(f"{phase}: candidate readiness is no longer a recorded failure")
            screens = audit.get("single_cause_structural_screens")
            if not isinstance(screens, dict) or not screens or any(value is not False for value in screens.values()):
                raise ValueError(f"{phase}: structural screen does not match locked failure")
        phases[phase] = {
            "audit_lf_sha256": actual_sha,
            "safety_checks_passed": True,
            "failed_checks": sorted(key for key, value in checks.items() if value is False),
            "candidate_gate_passed": False,
        }
    return {
        "schema_version": 1,
        "scope": "existing synthetic local development evidence only",
        "phase_count": len(phases),
        "phases": phases,
        "research_complete": True,
        "candidate_ready": False,
        "p12_ready": False,
        "quality_improved": False,
        "next_change": "separate bounded evidence contract design with human policy decisions",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, default=ROOT / "evidence")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = audit_closure(args.evidence_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f"P11 closure rejected: {exc}\n")
    body = json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    if args.output:
        args.output.write_text(body, encoding="utf-8", newline="\n")
    else:
        print(body, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
