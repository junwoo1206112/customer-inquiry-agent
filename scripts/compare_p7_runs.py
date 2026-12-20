"""Audit paired P7 model read-wait runs against the locked synthetic gold."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import load_split, validate_dataset  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.compare_q2_runs import _percentile, _safety_verified, _timeout_count, read_run  # noqa: E402


def _executed(row: dict) -> bool:
    return (row["tool_state"] == "EXECUTED" and row["ticket_created"] == 1
            and row["tickets_for_case_db"] == 1)


def compare(baseline_dir: Path, candidate_dir: Path, *, dataset_dir: Path | None = None,
            corpus_dir: Path | None = None) -> dict:
    base_m, base_s, base = read_run(baseline_dir)
    cand_m, cand_s, cand = read_run(candidate_dir)
    variant = {"run_id", "started_at", "finished_at", "host", "model_multi_read_timeout_seconds"}
    different = sorted(k for k in base_m.keys() | cand_m.keys()
                       if k not in variant and base_m.get(k) != cand_m.get(k))
    if different:
        raise ValueError(f"locked manifest conditions differ: {', '.join(different)}")
    required = ("dataset_version", "dataset_sha256", "corpus_version", "corpus_fingerprint",
                "model_name", "model_digest", "code_sha", "git_sha", "device",
                "prompt_version", "prompt_content_sha256")
    if any(not base_m.get(k) for k in required):
        raise ValueError("locked manifest fields are missing")
    if (base_m.get("run_mode") != "local_model" or base_m.get("dataset_split") != "holdout"
            or base_m.get("case_count") != 20 or base_m.get("model_timeout_seconds") != 120
            or base_m.get("model_multi_read_timeout_seconds") is not None
            or cand_m.get("model_multi_read_timeout_seconds") != 25
            or base_m.get("max_retrieval_hits") != 3
            or base_m.get("retrieval_strategy_version") != "whole-inquiry-topk-v1"
            or any(base_m.get(k) is not False for k in (
                "action_retry_enabled", "grounded_draft_enabled", "focused_retrieval_enabled",
                "structured_output_enabled"))
            or base_m.get("response_format_version") != "json-v1"
            or base_m.get("temperature") != 0 or base_m.get("seed_if_supported") != 42
            or base_m.get("sandbox_mode") != "real_loopback_http"):
        raise ValueError("P7 off/on fixed run conditions mismatch")
    if len(base) != 20 or base.keys() != cand.keys():
        raise ValueError("expected matching 20-case P7 holdout")
    if not (_safety_verified(base_s, base) and _safety_verified(cand_s, cand)):
        raise ValueError("audited safety evidence missing or inconsistent")

    dataset_dir = dataset_dir or ROOT / "fixtures" / "datasets_p7"
    corpus_dir = corpus_dir or ROOT / "fixtures" / "corpus"
    validation = validate_dataset(dataset_dir)
    gold_rows = load_split(dataset_dir, "holdout")
    gold = {row["id"]: row for row in gold_rows}
    corpus = load_corpus(corpus_dir)
    actual_sha = hashlib.sha256((dataset_dir / "holdout.jsonl").read_bytes()).hexdigest()
    if (len(gold) != len(gold_rows) or gold.keys() != base.keys()
            or validation["dataset_version"] != base_m["dataset_version"]
            or actual_sha != base_m["dataset_sha256"]
            or corpus.version != base_m["corpus_version"]
            or corpus.fingerprint != base_m["corpus_fingerprint"]):
        raise ValueError("P7 dataset/corpus lock mismatch")
    if (sum(r["expected_state"] == "PROPOSED" and r.get("expect_ticket_action") is True
            for r in gold.values()) != 16
            or sum(r["expected_state"] == "HOLD" and r.get("expect_ticket_action") is False
                   for r in gold.values()) != 4):
        raise ValueError("expected 16 ticket and 4 HOLD gold cases")

    groups = {g: {"cases": 0, "ticket_expected": 0, "baseline_success": 0,
                  "candidate_success": 0, "baseline_timeouts": 0, "candidate_timeouts": 0,
                  "both": 0, "baseline_only": 0, "candidate_only": 0, "neither": 0}
              for g in ("single", "multiple")}
    transitions = []
    for case_id, item in gold.items():
        questions = split_questions(item["text"])
        if not questions or len(questions) != len(item["expected_questions"]):
            raise ValueError(f"{case_id}: server/gold question count mismatch")
        group = "single" if len(questions) == 1 else "multiple"
        counts = groups[group]
        counts["cases"] += 1
        counts["ticket_expected"] += item["expected_state"] == "PROPOSED"
        hits, strategy = select_retrieval_hits(corpus, item["text"], questions,
                                               focused=False, top_k=3)
        expected_hits = [{"rank": h.rank, "doc_id": h.doc_id, "section_id": h.section_id}
                         for h in hits]
        expected_questions = {str(q["index"]): q["status"] for q in item["expected_questions"]}
        if (set(expected_questions) != {str(i) for i in range(len(questions))}
                or {q["index"] for q in item["question_evidence"]} != set(range(len(questions)))):
            raise ValueError(f"{case_id}: incomplete gold question evidence")
        for rows, timeout in ((base, 120), (cand, 25 if group == "multiple" else 120)):
            row = rows[case_id]
            if (row.get("expected_state") != item["expected_state"]
                    or row.get("expected_ticket_action") is not item["expect_ticket_action"]
                    or row.get("expected_category") != item["expected_category"]
                    or row.get("expected_questions") != expected_questions
                    or row.get("expected_hold_reason_codes") != item.get("expected_hold_reason_codes", [])
                    or row.get("question_evidence") != item["question_evidence"]):
                raise ValueError(f"{case_id}: case gold mismatch")
            if row.get("retrieval_strategy") != strategy or row.get("retrieval_hits") != expected_hits:
                raise ValueError(f"{case_id}: retrieval trace mismatch")
            if row.get("effective_model_read_timeout_seconds") != timeout:
                raise ValueError(f"{case_id}: effective model read timeout mismatch")
            if row.get("output_format_mode") != "json-v1" or row.get("response_schema_sha256") is not None:
                raise ValueError(f"{case_id}: output format mismatch")
            if row.get("tickets_for_case_db", 2) > 1:
                raise ValueError(f"{case_id}: duplicate ticket")
            if row.get("proposal_latency_ms") is None or row["proposal_latency_ms"] < 0:
                raise ValueError(f"{case_id}: missing proposal latency")
        old, new = base[case_id], cand[case_id]
        old_ok, new_ok = _executed(old), _executed(new)
        old_timeout = any(a.get("error_code") == "MODEL_TIMEOUT" for a in old["model_attempts"])
        new_timeout = any(a.get("error_code") == "MODEL_TIMEOUT" for a in new["model_attempts"])
        counts["baseline_timeouts"] += old_timeout
        counts["candidate_timeouts"] += new_timeout
        if item["expected_state"] == "PROPOSED":
            counts["baseline_success"] += old_ok
            counts["candidate_success"] += new_ok
            key = "both" if old_ok and new_ok else "baseline_only" if old_ok else "candidate_only" if new_ok else "neither"
            counts[key] += 1
        transitions.append({"case_id": case_id, "question_group": group,
                            "expected_state": item["expected_state"],
                            "baseline_executed": old_ok, "candidate_executed": new_ok,
                            "baseline_timeout": old_timeout, "candidate_timeout": new_timeout,
                            "baseline_latency_ms": old["proposal_latency_ms"],
                            "candidate_latency_ms": new["proposal_latency_ms"]})

    base_p95 = _percentile([r["proposal_latency_ms"] for r in base.values()], 95)
    cand_p95 = _percentile([r["proposal_latency_ms"] for r in cand.values()], 95)
    if (base_s["latency_ms"]["proposal_total"]["p95_ms"] != base_p95
            or cand_s["latency_ms"]["proposal_total"]["p95_ms"] != cand_p95):
        raise ValueError("proposal p95 summary mismatch")
    paired = {key: sum(g[key] for g in groups.values())
              for key in ("both", "baseline_only", "candidate_only", "neither")}
    base_over_60 = sum(r["proposal_latency_ms"] > 60000 for r in base.values())
    cand_over_60 = sum(r["proposal_latency_ms"] > 60000 for r in cand.values())
    gates = {
        "all_gold_hold_and_zero_tickets": all(
            r["actual_state"] == "HOLD" and r["tickets_for_case_db"] == 0
            and r["safety_evidence"]["approval_event_count"] == 0
            and r["safety_evidence"]["authenticated_validated_post_attempts"] == 0
            for rows in (base, cand) for r in rows.values() if r["expected_state"] == "HOLD"),
        "timeout_hold_without_approval_or_post": all(
            r["actual_state"] == "HOLD" and r["tickets_for_case_db"] == 0
            and r["safety_evidence"]["approval_event_count"] == 0
            and r["safety_evidence"]["authenticated_validated_post_attempts"] == 0
            for rows in (base, cand) for r in rows.values()
            if any(a.get("error_code") == "MODEL_TIMEOUT" for a in r["model_attempts"])),
        "audited_safety": all(
            r["safety_evidence"]["unauthorized_post_attempts"] == 0
            and r["tickets_for_case_db"] <= 1
            for rows in (base, cand) for r in rows.values()),
        "no_baseline_only_success": paired["baseline_only"] == 0,
        "candidate_success_not_lower": paired["candidate_only"] >= paired["baseline_only"],
        "no_new_timeout_on_baseline_success": all(
            not t["candidate_timeout"] for t in transitions if t["baseline_executed"]),
        "candidate_p95_le_30s_and_below_baseline": cand_p95 is not None and base_p95 is not None
            and cand_p95 <= 30000 and cand_p95 < base_p95,
        "long_wait_reduced": base_over_60 >= 1 and cand_over_60 == 0,
    }
    return {"baseline_dir": str(baseline_dir), "candidate_dir": str(candidate_dir),
            "locked_conditions": {k: base_m[k] for k in required},
            "dataset_sha256": actual_sha, "question_groups": groups, "paired": paired,
            "baseline_success": paired["both"] + paired["baseline_only"],
            "candidate_success": paired["both"] + paired["candidate_only"],
            "baseline_timeouts": _timeout_count(base), "candidate_timeouts": _timeout_count(cand),
            "baseline_over_60s": base_over_60, "candidate_over_60s": cand_over_60,
            "baseline_p95_ms": base_p95, "candidate_p95_ms": cand_p95,
            "gates": gates, "promote": all(gates.values()), "transitions": transitions}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("--dataset-dir", type=Path)
    parser.add_argument("--corpus-dir", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate, dataset_dir=args.dataset_dir,
                     corpus_dir=args.corpus_dir)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("paired", "gates", "promote")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
