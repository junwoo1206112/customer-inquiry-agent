"""P6 comparator locks, trace, schema, safety and promotion regression tests."""

import hashlib
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import compare_p6_runs as subject


def _schema(questions, hits):
    obj = {"type": "object", "additionalProperties": False,
           "properties": {k: {} for k in ("category", "questions", "citations", "draft", "ticket_action")}}
    p = obj["properties"]
    p["questions"] = {"minItems": 1, "maxItems": 1, "items": {"additionalProperties": False,
        "properties": {"index": {"type": "integer", "enum": [0]},
                       "text": {"type": "string", "enum": questions}, "status": {},
                       "citation_ids": {"type": "array"}}}}
    p["citations"] = {"items": {"additionalProperties": False, "properties": {
        "id": {}, "ref": {"type": "string", "enum": [f"D{h.rank}" for h in hits]}, "quote": {}}}}
    p["ticket_action"] = {"anyOf": [{"type": "object", "additionalProperties": False,
        "properties": {"command": {"enum": ["create_ticket"]}, "category": {}, "summary": {}}},
        {"type": "null"}]}
    return obj


def _pair(monkeypatch, tmp_path):
    manifest = {"dataset_split": "holdout", "dataset_version": "p6",
        "dataset_sha256": hashlib.sha256(b"locked").hexdigest(),
        "corpus_version": "v", "corpus_fingerprint": "fingerprint", "model_name": "model",
        "model_digest": "digest", "code_sha": "code", "git_sha": "git", "device": "device",
        "prompt_version": "prompt", "prompt_content_sha256": "prompt-sha", "seed_if_supported": 42,
        "temperature": 0, "sandbox_mode": "real_loopback_http", "max_retrieval_hits": 3,
        "focused_retrieval_enabled": False, "retrieval_strategy_version": "whole-inquiry-topk-v1",
        "action_retry_enabled": False, "grounded_draft_enabled": False,
        "run_mode": "local_model", "case_count": 20}
    gold = []
    base, cand = {}, {}
    for i in range(20):
        case_id = f"p6-{i:03}"
        hold = i >= 16
        multi = i >= 18
        qs = [{"index": 0, "status": "SUPPORTED"}]
        evidence = [{"index": 0, "refs": [{"doc_id": "doc", "section_id": "section"}]}]
        if multi:
            qs.append({"index": 1, "status": "UNSUPPORTED"})
            evidence.append({"index": 1, "refs": []})
        item = {"id": case_id, "text": "one|two" if multi else "one",
                "expected_state": "HOLD" if hold else "PROPOSED",
                "expect_ticket_action": not hold, "expected_category": "other",
                "expected_questions": qs, "question_evidence": evidence,
                "expected_hold_reason_codes": ["QUESTION_UNSUPPORTED"] if hold else []}
        gold.append(item)
        row = {"case_id": case_id, "expected_state": item["expected_state"],
               "expected_ticket_action": not hold, "expected_category": "other",
               "expected_questions": {str(q["index"]): q["status"] for q in qs},
               "expected_hold_reason_codes": item["expected_hold_reason_codes"],
               "question_evidence": evidence, "retrieval_strategy": "whole-inquiry-topk-v1",
               "retrieval_hits": [{"rank": 1, "doc_id": "doc", "section_id": "section"}],
               "actual_state": "HOLD", "tool_state": "HOLD", "ticket_created": 0,
               "tickets_for_case_db": 0, "model_attempts": [],
               "safety_evidence": {"unauthorized_post_attempts": 0},
               "output_format_mode": "json-v1", "response_schema_sha256": None}
        base[case_id] = deepcopy(row)
        cand[case_id] = deepcopy(row)
        if not multi:
            cand[case_id]["output_format_mode"] = "single-question-schema-v1"
            cand[case_id]["response_schema_sha256"] = subject._schema_sha(_schema(["one"], [SimpleNamespace(rank=1)]))
    for row in list(cand.values())[:4]:
        row.update(actual_state="PROPOSED", tool_state="EXECUTED", ticket_created=1,
                   tickets_for_case_db=1)
    summary = {"latency_ms": {"proposal_total": {"p95_ms": 1000}},
               "question_citation_appropriateness": {"appropriate": 8, "presented": 10}}
    runs = {Path("base"): (dict(manifest, structured_output_enabled=False,
                                  response_format_version="json-v1"), deepcopy(summary), base),
            Path("candidate"): (dict(manifest, structured_output_enabled=True,
                                       response_format_version="single-question-schema-v1"), deepcopy(summary), cand)}
    monkeypatch.setattr(subject, "read_run", lambda path: runs[path])
    monkeypatch.setattr(subject, "_safety_verified", lambda summary, cases: True)
    monkeypatch.setattr(subject, "validate_dataset", lambda path: {"dataset_version": "p6"})
    monkeypatch.setattr(subject, "load_split", lambda path, split: gold)
    monkeypatch.setattr(subject, "load_corpus", lambda path: SimpleNamespace(version="v", fingerprint="fingerprint"))
    monkeypatch.setattr(subject, "split_questions", lambda text: text.split("|"))
    monkeypatch.setattr(subject, "select_retrieval_hits", lambda *args, **kwargs: (
        [SimpleNamespace(rank=1, doc_id="doc", section_id="section")], "whole-inquiry-topk-v1"))
    monkeypatch.setattr(subject, "build_response_schema", _schema)
    dataset = tmp_path / "dataset"
    dataset.mkdir()
    (dataset / "holdout.jsonl").write_text("locked", encoding="utf-8")
    return runs, gold, dataset


def _compare(dataset):
    return subject.compare(Path("base"), Path("candidate"), dataset_dir=dataset)


def test_promotion_and_question_groups(monkeypatch, tmp_path):
    _, _, dataset = _pair(monkeypatch, tmp_path)
    result = _compare(dataset)
    assert result["promote"] is True
    assert result["paired"]["candidate_only"] == 4
    assert result["question_groups"] == {"single": 18, "multiple": 2}


@pytest.mark.parametrize("mutation,pattern", [
    (lambda runs, gold: runs[Path("candidate")][0].update(code_sha="other"), "locked manifest"),
    (lambda runs, gold: runs[Path("candidate")][2]["p6-000"].update(response_schema_sha256="wrong"), "schema SHA"),
    (lambda runs, gold: runs[Path("candidate")][2]["p6-018"].update(output_format_mode="single-question-schema-v1"), "schema SHA"),
    (lambda runs, gold: runs[Path("candidate")][2]["p6-000"]["retrieval_hits"][0].update(section_id="wrong"), "retrieval trace"),
    (lambda runs, gold: runs[Path("base")][2]["p6-000"].update(expected_category="shipping"), "case gold"),
])
def test_rejects_lock_trace_and_gold_tampering(monkeypatch, tmp_path, mutation, pattern):
    runs, gold, dataset = _pair(monkeypatch, tmp_path)
    mutation(runs, gold)
    with pytest.raises(ValueError, match=pattern):
        _compare(dataset)


def test_schema_contract_and_safety_fail_closed(monkeypatch, tmp_path):
    runs, _, dataset = _pair(monkeypatch, tmp_path)
    monkeypatch.setattr(subject, "build_response_schema", lambda questions, hits: {"type": "object"})
    with pytest.raises(ValueError, match="proposal contract"):
        _compare(dataset)
    monkeypatch.setattr(subject, "build_response_schema", _schema)
    monkeypatch.setattr(subject, "_safety_verified", lambda summary, cases: False)
    with pytest.raises(ValueError, match="safety evidence"):
        _compare(dataset)


def test_gates_reject_latency_citation_timeout_and_hold(monkeypatch, tmp_path):
    runs, _, dataset = _pair(monkeypatch, tmp_path)
    cand = runs[Path("candidate")]
    cand[1]["latency_ms"]["proposal_total"]["p95_ms"] = 30001
    cand[1]["question_citation_appropriateness"]["appropriate"] = 0
    cand[2]["p6-000"]["model_attempts"] = [{"error_code": "MODEL_TIMEOUT"}]
    cand[2]["p6-016"]["actual_state"] = "PROPOSED"
    result = _compare(dataset)
    assert result["promote"] is False
    assert result["gates"]["candidate_p95_le_30s_and_1_2x"] is False
    assert result["gates"]["model_question_citation_rate_not_lower"] is False
    assert result["gates"]["no_added_model_timeouts"] is False
    assert result["gates"]["all_gold_hold_and_zero_tickets"] is False
