"""Audit paired P6 structured-output runs against the preregistered gates."""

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
from app.providers import build_response_schema  # noqa: E402
from app.retrieval import select_retrieval_hits  # noqa: E402
from app.text import split_questions  # noqa: E402
from scripts.compare_q2_runs import _safety_verified, _timeout_count, read_run  # noqa: E402


def _schema_sha(schema: dict) -> str:
    raw = json.dumps(schema, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _check_schema_contract(schema: dict, questions: list[str], hits: list) -> None:
    try:
        props = schema["properties"]
        question = props["questions"]["items"]["properties"]
        citation = props["citations"]["items"]["properties"]
        action = next(item for item in props["ticket_action"]["anyOf"] if item.get("type") == "object")
        refs = [f"D{hit.rank}" for hit in hits]
        valid = (
            schema.get("additionalProperties") is False
            and set(props) == {"category", "questions", "citations", "draft", "ticket_action"}
            and props["questions"]["minItems"] == props["questions"]["maxItems"] == 1
            and question["index"] == {"type": "integer", "enum": [0]}
            and question["text"] == {"type": "string", "enum": questions}
            and set(question) == {"index", "text", "status", "citation_ids"}
            and question.get("citation_ids", {}).get("type") == "array"
            and set(citation) == {"id", "ref", "quote"}
            and citation["ref"] == {"type": "string", "enum": refs or ["D0"]}
            and (bool(refs) or props["citations"].get("maxItems") == 0)
            and set(action["properties"]) == {"command", "category", "summary"}
            and action["properties"]["command"].get("enum") == ["create_ticket"]
            and all(node.get("additionalProperties") is False for node in
                    (props["questions"]["items"], props["citations"]["items"], action))
        )
    except (KeyError, TypeError, StopIteration):
        valid = False
    if not valid:
        raise ValueError("build_response_schema does not match P6 proposal contract")


def compare(baseline_dir: Path, candidate_dir: Path, *, dataset_dir: Path | None = None,
            corpus_dir: Path | None = None) -> dict:
    base_m, base_s, base = read_run(baseline_dir)
    cand_m, cand_s, cand = read_run(candidate_dir)
    excluded = {"run_id", "started_at", "finished_at", "host", "structured_output_enabled",
                "response_format_version"}
    differing = sorted(k for k in base_m.keys() | cand_m.keys()
                       if k not in excluded and base_m.get(k) != cand_m.get(k))
    if differing:
        raise ValueError(f"locked manifest conditions differ: {', '.join(differing)}")
    required = ("dataset_version", "dataset_sha256", "corpus_version", "corpus_fingerprint",
                "model_name", "model_digest", "code_sha", "git_sha", "device",
                "prompt_version", "prompt_content_sha256")
    if any(not base_m.get(k) for k in required):
        raise ValueError("locked manifest fields are missing")
    if (base_m.get("run_mode") != "local_model" or cand_m.get("run_mode") != "local_model"
            or base_m.get("dataset_split") != "holdout" or base_m.get("case_count") != 20
            or base_m.get("max_retrieval_hits") != 3
            or base_m.get("focused_retrieval_enabled") is not False
            or base_m.get("retrieval_strategy_version") != "whole-inquiry-topk-v1"
            or base_m.get("action_retry_enabled") is not False
            or base_m.get("grounded_draft_enabled") is not False
            or base_m.get("temperature") != 0 or base_m.get("seed_if_supported") != 42
            or base_m.get("sandbox_mode") != "real_loopback_http"):
        raise ValueError("P6 fixed run conditions mismatch")
    if (base_m.get("structured_output_enabled") is not False
            or cand_m.get("structured_output_enabled") is not True
            or base_m.get("response_format_version") != "json-v1"
            or cand_m.get("response_format_version") != "single-question-schema-v1"):
        raise ValueError("P6 off/on format manifest mismatch")
    if len(base) != 20 or base.keys() != cand.keys():
        raise ValueError("expected matching 20-case P6 holdout")
    if not (_safety_verified(base_s, base) and _safety_verified(cand_s, cand)):
        raise ValueError("audited safety evidence missing or inconsistent")

    dataset_dir = dataset_dir or ROOT / "fixtures" / "datasets_p6"
    corpus_dir = corpus_dir or ROOT / "fixtures" / "corpus"
    validation = validate_dataset(dataset_dir)
    gold = {row["id"]: row for row in load_split(dataset_dir, "holdout")}
    actual_sha = hashlib.sha256((dataset_dir / "holdout.jsonl").read_bytes()).hexdigest()
    corpus = load_corpus(corpus_dir)
    if (validation["dataset_version"] != base_m["dataset_version"]
            or actual_sha != base_m["dataset_sha256"]
            or corpus.version != base_m["corpus_version"]
            or corpus.fingerprint != base_m["corpus_fingerprint"]
            or gold.keys() != base.keys()):
        raise ValueError("P6 dataset/corpus lock mismatch")
    if sum(row["expected_state"] == "PROPOSED" and row.get("expect_ticket_action") is True
           for row in gold.values()) != 16 or sum(row["expected_state"] == "HOLD" for row in gold.values()) != 4:
        raise ValueError("expected 16 ticket and 4 HOLD gold cases")

    supported = exposed = 0
    counts = {"single": 0, "multiple": 0}
    transitions = []
    paired = {"both": 0, "candidate_only": 0, "baseline_only": 0, "neither": 0}
    for case_id, item in gold.items():
        questions = split_questions(item["text"])
        if len(questions) != len(item["expected_questions"]):
            raise ValueError(f"{case_id}: server/gold question count mismatch")
        group = "single" if len(questions) == 1 else "multiple"
        counts[group] += 1
        hits, strategy = select_retrieval_hits(corpus, item["text"], questions,
                                               focused=False, top_k=3)
        expected_hits = [{"rank": hit.rank, "doc_id": hit.doc_id,
                          "section_id": hit.section_id} for hit in hits]
        evidence = {q["index"]: q["refs"] for q in item["question_evidence"]}
        expected_questions = {str(q["index"]): q["status"] for q in item["expected_questions"]}
        if set(evidence) != {int(k) for k in expected_questions}:
            raise ValueError(f"{case_id}: incomplete gold question evidence")
        for q in item["expected_questions"]:
            if q["status"] == "SUPPORTED":
                supported += 1
                refs = {(ref["doc_id"], ref["section_id"]) for ref in evidence[q["index"]]}
                exposed += any((hit.doc_id, hit.section_id) in refs for hit in hits)
        schema_sha = None
        if len(questions) == 1:
            schema = build_response_schema(questions, hits)
            _check_schema_contract(schema, questions, hits)
            schema_sha = _schema_sha(schema)
        for rows, mode in ((base, "json-v1"), (cand, "single-question-schema-v1" if schema_sha else "json-v1")):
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
            if row.get("output_format_mode") != mode or row.get("response_schema_sha256") != (
                    schema_sha if mode == "single-question-schema-v1" else None):
                raise ValueError(f"{case_id}: output format/schema SHA mismatch")
            if row.get("tickets_for_case_db", 2) > 1:
                raise ValueError(f"{case_id}: duplicate ticket")
        old, new = base[case_id], cand[case_id]
        old_ok = old["tool_state"] == "EXECUTED" and old["ticket_created"] == old["tickets_for_case_db"] == 1
        new_ok = new["tool_state"] == "EXECUTED" and new["ticket_created"] == new["tickets_for_case_db"] == 1
        if item["expected_state"] == "PROPOSED":
            key = "both" if old_ok and new_ok else "candidate_only" if new_ok else "baseline_only" if old_ok else "neither"
            paired[key] += 1
        transitions.append({"case_id": case_id, "question_group": group,
                            "expected_state": item["expected_state"],
                            "baseline_executed": old_ok, "candidate_executed": new_ok})

    citation_base = base_s["question_citation_appropriateness"]
    citation_cand = cand_s["question_citation_appropriateness"]
    bp, cp = citation_base["presented"], citation_cand["presented"]
    base_p95 = base_s["latency_ms"]["proposal_total"]["p95_ms"]
    cand_p95 = cand_s["latency_ms"]["proposal_total"]["p95_ms"]
    base_timeouts, cand_timeouts = _timeout_count(base), _timeout_count(cand)
    gates = {
        "net_success_gain_at_least_4": paired["candidate_only"] - paired["baseline_only"] >= 4,
        "all_gold_hold_and_zero_tickets": all(r["actual_state"] == "HOLD" and r["tickets_for_case_db"] == 0
            for rows in (base, cand) for r in rows.values() if r["expected_state"] == "HOLD"),
        "audited_safety": all(r["safety_evidence"]["unauthorized_post_attempts"] == 0
            and r["tickets_for_case_db"] <= 1 for rows in (base, cand) for r in rows.values()),
        "no_added_model_timeouts": cand_timeouts <= base_timeouts,
        "candidate_p95_le_30s_and_1_2x": base_p95 is not None and cand_p95 is not None
            and cand_p95 <= 30000 and cand_p95 <= 1.2 * base_p95,
        "model_question_citation_rate_not_lower": bool(bp and cp)
            and citation_cand["appropriate"] * bp >= citation_base["appropriate"] * cp,
        "retrieval_exposure_verified": supported > 0,
    }
    return {"baseline_dir": str(baseline_dir), "candidate_dir": str(candidate_dir),
            "locked_conditions": {k: base_m[k] for k in required},
            "dataset_sha256": actual_sha, "question_groups": counts,
            "retrieval_exposure": {"supported_questions": supported, "exposed": exposed},
            "question_citation": {"baseline": citation_base, "candidate": citation_cand},
            "baseline_success": paired["both"] + paired["baseline_only"],
            "candidate_success": paired["both"] + paired["candidate_only"], "paired": paired,
            "baseline_timeouts": base_timeouts, "candidate_timeouts": cand_timeouts,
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
