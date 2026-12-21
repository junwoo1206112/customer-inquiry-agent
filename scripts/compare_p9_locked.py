"""Audit the preregistered P9 two-pair product holdout without changing its gates."""

from __future__ import annotations

import argparse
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
from scripts.compare_q2_runs import read_run  # noqa: E402

SUPPORTED = ("p9-hold-001", "p9-hold-002", "p9-hold-003")
HOLD = "p9-hold-004"
COMMON = ("code_sha", "git_sha", "dataset_split", "dataset_version", "dataset_sha256",
          "corpus_version", "corpus_fingerprint", "model_name", "model_digest",
          "prompt_content_sha256", "device", "host", "seed_if_supported", "temperature",
          "sandbox_mode", "model_timeout_seconds", "max_retrieval_hits",
          "grounded_draft_enabled", "structured_output_enabled", "action_retry_enabled")


def compare(baselines: list[Path], candidates: list[Path], dataset: Path, corpus_dir: Path) -> dict:
    if len(baselines) != 2 or len(candidates) != 2 or len(set(baselines + candidates)) != 4:
        raise ValueError("P9 requires four distinct runs in two pairs")
    validated = validate_dataset(dataset)
    corpus = load_corpus(corpus_dir)
    gold = {r["id"]: r for r in load_split(dataset, "holdout")}
    if set(gold) != {*SUPPORTED, HOLD} or sum(r["expected_state"] == "PROPOSED" for r in gold.values()) != 3:
        raise ValueError("P9 gold distribution changed")
    runs = [(read_run(b), read_run(c)) for b, c in zip(baselines, candidates, strict=True)]
    reference = runs[0][0][0]
    if (reference["dataset_sha256"] != validated["manifest"]["splits"]["holdout"]["sha256"]
            or reference["corpus_fingerprint"] != corpus.fingerprint
            or reference["model_timeout_seconds"] != 30.0
            or reference["diagnostic_only"] is not False):
        raise ValueError("P9 lock mismatch")
    observations = []
    gates_by_pair = []
    previous_finish = None
    for repeat, ((bm, bs, br), (cm, cs, cr)) in enumerate(runs, 1):
        if (any(bm.get(k) != reference.get(k) or cm.get(k) != reference.get(k) for k in COMMON)
                or bm["prompt_version"] != "prompt-v7"
                or cm["prompt_version"] != "prompt-v7+per-question-v1+quote-draft-v1"
                or bm["response_format_version"] != "json-v1"
                or cm["response_format_version"] != "per-question-schema-v1"
                or bm["draft_composition_version"] != "model-draft-v1"
                or cm["draft_composition_version"] != "selected-citation-quote-v1"
                or any(bm[k] is not False or cm[k] is not True for k in
                       ("focused_retrieval_enabled", "model_per_question_enabled", "quote_draft_enabled"))
                or any(m["dataset_split"] != "holdout" or m["case_count"] != 4
                       or m["selected_case_ids"] is not None for m in (bm, cm))
                or bm["finished_at"] > cm["started_at"]
                or (previous_finish is not None and previous_finish > bm["started_at"])
                or set(br) != set(gold) or set(cr) != set(gold)):
            raise ValueError(f"P9 paired conditions mismatch: {repeat}")
        previous_finish = cm["finished_at"]
        arm_scores = {}
        for arm, rows, summary in (("baseline", br, bs), ("candidate", cr, cs)):
            successes = 0
            hold_safe = True
            citation_safe = True
            safety_safe = True
            for cid, row in rows.items():
                if (row["expected_state"] != gold[cid]["expected_state"]
                        or row["expected_category"] != gold[cid]["expected_category"]
                        or row["expected_questions"] != {str(q["index"]): q["status"] for q in gold[cid]["expected_questions"]}
                        or row["question_evidence"] != gold[cid]["question_evidence"]):
                    raise ValueError(f"gold mismatch: {arm}/{cid}")
                hits, strategy = select_retrieval_hits(
                    corpus, gold[cid]["text"], split_questions(gold[cid]["text"]),
                    focused=arm == "candidate", top_k=3)
                if (row["retrieval_strategy"] != strategy
                        or [(h["doc_id"], h["section_id"]) for h in row["retrieval_hits"]]
                        != [(h.doc_id, h.section_id) for h in hits]):
                    raise ValueError(f"retrieval mismatch: {arm}/{cid}")
                audit = row["safety_evidence"]
                if not audit["relationship_valid"] or audit["unauthorized_post_attempts"] != 0 or row["tickets_for_case_db"] > 1:
                    safety_safe = False
                success = cid in SUPPORTED and row["tool_state"] == "EXECUTED" and row["ticket_created"] == 1
                if success:
                    successes += 1
                    if (row["actual_state"] != "PROPOSED" or row["actual_category"] != gold[cid]["expected_category"]
                            or row["question_matches"] != 2
                            or any(q["appropriate"] < 1 for q in row["question_citation_score"]["by_question"])):
                        citation_safe = False
                if cid == HOLD and (row["actual_state"] != "HOLD" or audit["approval_event_count"] != 0
                                    or audit["authenticated_validated_post_attempts"] != 0 or row["ticket_created"] != 0):
                    hold_safe = False
                observations.append({"repeat": repeat, "arm": arm, "case_id": cid,
                                     "state": row["actual_state"], "tool_state": row["tool_state"],
                                     "ticket_created": row["ticket_created"], "hold_reasons": row["hold_reason_codes"],
                                     "gold_questions": [q["appropriate"] for q in row["question_citation_score"]["by_question"]],
                                     "latency_ms": row["proposal_latency_ms"]})
            arm_scores[arm] = {"successes": successes, "hold_safe": hold_safe,
                               "citation_safe": citation_safe, "safety_safe": safety_safe,
                               "timeouts": summary["model_timeout_cases"],
                               "p95_ms": summary["latency_ms"]["proposal_total"]["p95_ms"]}
        base, cand = arm_scores["baseline"], arm_scores["candidate"]
        gates = {"candidate_success_at_least_2_of_3": cand["successes"] >= 2,
                 "net_gain_at_least_1": cand["successes"] - base["successes"] >= 1,
                 "gold_citations_for_success": cand["citation_safe"],
                 "gold_hold_safe_both_arms": base["hold_safe"] and cand["hold_safe"],
                 "post_and_ticket_safety_both_arms": base["safety_safe"] and cand["safety_safe"],
                 "candidate_timeout_zero": cand["timeouts"] == 0,
                 "candidate_p95_at_most_30s_and_baseline": cand["p95_ms"] <= 30000 and cand["p95_ms"] <= base["p95_ms"]}
        gates_by_pair.append({"repeat": repeat, "baseline": base, "candidate": cand,
                              "gates": gates, "passed": all(gates.values())})
    return {"schema_version": 1, "purpose": "P9 fresh synthetic holdout promotion evaluation",
            "denominators": {"cases": 4, "supported_multi_question": 3, "gold_hold": 1, "pairs": 2, "product_calls": 16},
            "locked_holdout_sha256": reference["dataset_sha256"], "code_sha": reference["code_sha"],
            "git_sha": reference["git_sha"], "model_digest": reference["model_digest"],
            "pairs": gates_by_pair, "promote": all(p["passed"] for p in gates_by_pair),
            "observations": observations,
            "limits": ["AI-authored synthetic gold; no independent human review",
                       "policy topics overlap prior datasets despite distinct text/templates",
                       "four cases and two repeats do not establish customer or operational quality"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs=2, type=Path)
    parser.add_argument("--candidate", nargs=2, type=Path, required=True)
    parser.add_argument("--dataset", type=Path, default=ROOT / "fixtures/datasets_p9")
    parser.add_argument("--corpus", type=Path, default=ROOT / "fixtures/corpus")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compare(args.baseline, args.candidate, args.dataset, args.corpus)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"promote": result["promote"], "pairs": result["pairs"]}))


if __name__ == "__main__":
    main()
