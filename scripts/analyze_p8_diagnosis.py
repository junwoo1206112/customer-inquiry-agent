"""Cross-check repeated P8 product runs and separate streaming observations."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.evaluate import load_split, validate_dataset  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.compare_q2_runs import _safety_verified, read_run  # noqa: E402

LOCKED = ("dataset_split", "dataset_version", "dataset_sha256", "corpus_version",
          "corpus_fingerprint", "model_name", "model_digest", "code_sha", "git_sha",
          "prompt_version", "prompt_content_sha256", "device", "seed_if_supported",
          "temperature", "model_timeout_seconds", "multi_read_timeout_seconds",
          "max_retrieval_hits", "retrieval_strategy_version", "sandbox_mode")


def analyze(run_dirs: list[Path], stream_path: Path, dataset_dir: Path) -> dict:
    if len(run_dirs) < 2:
        raise ValueError("at least two product repetitions required")
    runs = [read_run(path) for path in run_dirs]
    reference = runs[0][0]
    validation = validate_dataset(dataset_dir)
    gold_rows = load_split(dataset_dir, "dev")
    gold = {row["id"]: row for row in gold_rows}
    if (validation["holdout_count"] != 0 or reference["dataset_split"] != "dev"
            or reference["diagnostic_only"] is not True or reference["dataset_sha256"] != validation["manifest"]["splits"]["dev"]["sha256"]):
        raise ValueError("P8 diagnostic development dataset lock mismatch")
    for manifest, summary, rows in runs:
        if (any(manifest.get(key) != reference.get(key) for key in LOCKED)
                or set(rows) != set(gold) or manifest["case_count"] != len(rows)
                or summary["case_count"] != len(rows) or not _safety_verified(summary, rows)):
            raise ValueError("product repetition manifest, case, summary, or safety mismatch")
    stream = json.loads(stream_path.read_text(encoding="utf-8"))
    stream_manifest = stream["manifest"]
    if (stream_manifest["mode"] != "development_streaming_probe_not_product_path"
            or stream_manifest["git_sha"] != reference["git_sha"]
            or stream_manifest["code_sha"] != reference["code_sha"]
            or stream_manifest["model_digest"] != reference["model_digest"]
            or stream_manifest["dataset_dev_sha256"] != reference["dataset_sha256"]
            or stream_manifest["corpus_fingerprint"] != reference["corpus_fingerprint"]
            or stream_manifest["prompt_content_sha256"] != reference["prompt_content_sha256"]
            or set(stream_manifest["case_ids"]) != set(gold)
            or stream_manifest["repeats_per_case"] != len(runs)
            or len(stream["observations"]) != len(gold) * stream_manifest["repeats_per_case"]):
        raise ValueError("stream diagnostic source or repetition mismatch")
    stream_by_case: dict[str, list[dict]] = {case_id: [] for case_id in gold}
    seen = set()
    for observation in stream["observations"]:
        key = (observation["case_id"], observation["repeat"])
        if (observation["case_id"] not in gold or key in seen
                or not 1 <= observation["repeat"] <= stream_manifest["repeats_per_case"]):
            raise ValueError("invalid stream observation identity")
        seen.add(key)
        stream_by_case[observation["case_id"]].append(observation)

    results = []
    reason_counts: Counter[str] = Counter()
    total_timeouts = total_tickets = total_posts = 0
    for case_id, gold_row in gold.items():
        questions = split_questions(gold_row["text"])
        gold_refs = {(ref["doc_id"], ref["section_id"]) for ref in gold_row["allowed_evidence"]}
        observations = []
        for repeat, (_, _, rows) in enumerate(runs, 1):
            row = rows[case_id]
            hits = {(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]}
            if len(questions) != row["question_total"] or row["expected_state"] != gold_row["expected_state"]:
                raise ValueError(f"question/gold mismatch: {case_id}")
            timeout = "MODEL_TIMEOUT" in row["hold_reason_codes"]
            reasons = row["hold_reason_codes"]
            reason_counts.update(reasons)
            total_timeouts += int(timeout)
            total_tickets += row["ticket_created"]
            total_posts += row["safety_evidence"]["authenticated_validated_post_attempts"]
            observations.append({"repeat": repeat, "state": row["actual_state"], "model_ms": row["model_latency_ms"],
                                 "question_matches": row["question_matches"], "question_total": row["question_total"],
                                 "gold_exposed": len(gold_refs & hits), "gold_total": len(gold_refs),
                                 "hold_reasons": reasons, "model_timeout": timeout,
                                 "ticket_created": row["ticket_created"]})
        streams = sorted(stream_by_case[case_id], key=lambda item: item["repeat"])
        results.append({"case_id": case_id, "gold_state": gold_row["expected_state"],
                        "ticket_expected": bool(gold_row["expect_ticket_action"]),
                        "question_count": len(questions), "product": observations,
                        "stream": [{"repeat": item["repeat"], "first_event_ms": item["first_chunk_ms"],
                                    "first_content_ms": item["first_content_ms"], "done": item["done"],
                                    "elapsed_ms": item["elapsed_ms"], "error": item["error"]} for item in streams]})
    all_streams = stream["observations"]
    return {"product_runs": [str(path) for path in run_dirs], "stream_path": str(stream_path),
            "locked_conditions": {key: reference[key] for key in LOCKED},
            "denominators": {"cases": len(gold), "product_repetitions": len(runs),
                             "product_calls": len(gold) * len(runs), "stream_calls": len(all_streams),
                             "ticket_expected_calls": sum(row["expect_ticket_action"] for row in gold_rows) * len(runs)},
            "product": {"model_timeouts": total_timeouts, "ticket_created": total_tickets,
                        "validated_post_attempts": total_posts, "hold_reason_occurrences": dict(sorted(reason_counts.items()))},
            "stream": {"first_event_observed": sum(item["first_chunk_ms"] is not None for item in all_streams),
                       "first_content_observed": sum(item["first_content_ms"] is not None for item in all_streams),
                       "completed": sum(item["done"] is True for item in all_streams),
                       "parent_cutoffs": sum(item["error"] == "PARENT_TIMEOUT" for item in all_streams)},
            "cases": results,
            "interpretation_limit": "stream:true is a separate request; a 25s parent cutoff and 120s product read timeout do not reveal an internal model root cause"}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--stream", type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures" / "datasets_p8")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.runs, args.stream, args.dataset)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"denominators": result["denominators"], "product": result["product"],
                      "stream": result["stream"]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
