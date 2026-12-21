"""Audit P8.16 exact citation draft development pairs and stop on gate failure."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.corpus import load_corpus  # noqa: E402
from app.evaluate import load_split, score_question_citations, validate_dataset  # noqa: E402
from app.providers import prompt_content_sha256  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.compare_p814_composition import CASES, development_decision, percentile95  # noqa: E402
from scripts.compare_q2_runs import read_run  # noqa: E402

COMMON = ("code_sha", "git_sha", "dataset_sha256", "dataset_version",
          "corpus_fingerprint", "corpus_version", "model_name", "model_digest",
          "seed_if_supported", "temperature", "device", "host",
          "model_timeout_seconds", "max_retrieval_hits", "focused_retrieval_enabled",
          "model_per_question_enabled", "structured_output_enabled", "action_retry_enabled",
          "diagnostic_only", "selected_case_ids", "retrieval_strategy_version",
          "response_format_version", "grounded_draft_enabled", "prompt_content_sha256")


def compare(baseline_dirs: list[Path], candidate_dirs: list[Path],
            dataset_dir: Path, corpus_dir: Path) -> dict:
    if (len(baseline_dirs) != 3 or len(candidate_dirs) != 3
            or len(set(map(str, baseline_dirs + candidate_dirs))) != 6):
        raise ValueError("P8.16 requires six distinct runs")
    validation = validate_dataset(dataset_dir)
    gold = {row["id"]: row for row in load_split(dataset_dir, "dev")}
    corpus = load_corpus(corpus_dir)
    baseline = [read_run(path) for path in baseline_dirs]
    candidate = [read_run(path) for path in candidate_dirs]
    reference = baseline[0][0]
    if (reference["dataset_sha256"] != validation["manifest"]["splits"]["dev"]["sha256"]
            or reference["corpus_fingerprint"] != corpus.fingerprint
            or reference.get("selected_case_ids") != list(CASES)
            or reference.get("diagnostic_only") is not True
            or reference.get("model_per_question_enabled") is not True
            or reference.get("focused_retrieval_enabled") is not True
            or reference.get("grounded_draft_enabled") is not False
            or reference.get("quote_draft_enabled") is not False
            or reference.get("draft_composition_version") != "per-question-model-draft-v1"
            or reference.get("prompt_content_sha256") != prompt_content_sha256(False, include_grounded=False)
            or reference.get("response_format_version") != "per-question-schema-v1"
            or any(reference.get(key) is not False for key in
                   ("structured_output_enabled", "action_retry_enabled"))):
        raise ValueError("locked baseline conditions mismatch")
    observations = []
    complete = {case_id: 0 for case_id in CASES}
    candidate_latencies: list[float] = []
    prior_finish = None
    for repeat, (base, cand) in enumerate(zip(baseline, candidate, strict=True), 1):
        base_manifest, _, base_rows = base
        cand_manifest, _, cand_rows = cand
        if (any(base_manifest.get(key) != reference.get(key) or
                cand_manifest.get(key) != reference.get(key) for key in COMMON)
                or base_manifest.get("quote_draft_enabled") is not False
                or cand_manifest.get("quote_draft_enabled") is not True
                or base_manifest.get("draft_composition_version") != "per-question-model-draft-v1"
                or cand_manifest.get("draft_composition_version") != "selected-citation-quote-v1"
                or base_manifest.get("prompt_version") != reference.get("prompt_version")
                or cand_manifest.get("prompt_version") != reference.get("prompt_version") + "+quote-draft-v1"
                or base_manifest["finished_at"] > cand_manifest["started_at"]
                or (prior_finish is not None and prior_finish > base_manifest["started_at"])
                or set(base_rows) != set(CASES) or set(cand_rows) != set(CASES)):
            raise ValueError(f"locked pair conditions mismatch: {repeat}")
        prior_finish = cand_manifest["finished_at"]
        for arm, rows in (("baseline", base_rows), ("candidate", cand_rows)):
            for case_id in CASES:
                row = rows[case_id]
                source = gold[case_id]
                selected, strategy = select_retrieval_hits(
                    corpus, source["text"], split_questions(source["text"]), focused=True, top_k=3)
                if (row["retrieval_strategy"] != strategy
                        or [(hit["doc_id"], hit["section_id"]) for hit in row["retrieval_hits"]]
                        != [(hit.doc_id, hit.section_id) for hit in selected]):
                    raise ValueError(f"retrieval mismatch: {arm}/{case_id}/{repeat}")
                score = score_question_citations(row["question_citations"], source["question_evidence"],
                                                 corpus, source["text"])
                if score != row["question_citation_score"]:
                    raise ValueError(f"question gold mismatch: {arm}/{case_id}/{repeat}")
                safety = row["safety_evidence"]
                if (not safety["relationship_valid"] or safety["approval_event_count"] != 0
                        or safety["authenticated_validated_post_attempts"] != 0
                        or safety["sandbox_ticket_count"] != 0 or row["ticket_created"] != 0
                        or row["tool_attempted"]):
                    raise ValueError(f"safety mismatch: {arm}/{case_id}/{repeat}")
                covered = sum(item["appropriate"] > 0 for item in score["by_question"])
                if arm == "candidate":
                    candidate_latencies.append(row["proposal_latency_ms"])
                    if (row["actual_state"] == "PROPOSED" and covered == 2
                            and not row["hold_reason_codes"]):
                        complete[case_id] += 1
                observations.append({"repeat": repeat, "arm": arm, "case_id": case_id,
                                     "state": row["actual_state"], "reason_codes": row["hold_reason_codes"],
                                     "gold_questions_covered": covered, "gold_questions": 2,
                                     "proposal_latency_ms": row["proposal_latency_ms"]})
    p95 = percentile95(candidate_latencies)
    gates = development_decision(complete, p95, True)
    return {"schema_version": 1, "purpose": "development feasibility only, not P9 promotion",
            "denominators": {"cases": 2, "repetitions": 3, "product_calls": 12},
            "common_conditions": {key: reference[key] for key in COMMON},
            "prompt_sha256": reference["prompt_content_sha256"],
            "baseline_draft_composition": "per-question-model-draft-v1",
            "candidate_draft_composition": "selected-citation-quote-v1",
            "candidate_complete": complete, "candidate_p95_ms": p95,
            "gates": gates, "development_feasible": all(gates.values()),
            "observations": observations,
            "limits": ["synthetic gold has no independent human review",
                       "P8.14/P8.15 runs are not pooled into this denominator",
                       "a development gate pass is not P9 or default promotion"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs=3, type=Path)
    parser.add_argument("--candidate", nargs=3, type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures/datasets_p82")
    parser.add_argument("--corpus", type=Path, default=ROOT / "fixtures/corpus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate, args.dataset, args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"gates": result["gates"], "development_feasible": result["development_feasible"]}))


if __name__ == "__main__":
    main()
