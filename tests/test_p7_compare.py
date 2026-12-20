"""P7 paired comparator locks, read-wait trace, safety, and promotion gates."""

import hashlib
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace

import pytest

from scripts import compare_p7_runs as subject


def _pair(monkeypatch, tmp_path):
    manifest = {
        "dataset_split": "holdout", "dataset_version": "p7",
        "dataset_sha256": hashlib.sha256(b"locked").hexdigest(),
        "corpus_version": "v", "corpus_fingerprint": "fingerprint",
        "model_name": "model", "model_digest": "digest", "code_sha": "code", "git_sha": "git",
        "device": "device", "prompt_version": "prompt", "prompt_content_sha256": "prompt-sha",
        "seed_if_supported": 42, "temperature": 0, "sandbox_mode": "real_loopback_http",
        "max_retrieval_hits": 3, "focused_retrieval_enabled": False,
        "retrieval_strategy_version": "whole-inquiry-topk-v1", "action_retry_enabled": False,
        "grounded_draft_enabled": False, "structured_output_enabled": False,
        "response_format_version": "json-v1", "run_mode": "local_model", "case_count": 20,
        "model_timeout_seconds": 120,
    }
    gold, base, cand = [], {}, {}
    for i in range(20):
        case_id = f"p7-{i:03}"
        multi = i >= 12
        hold = i >= 16
        questions = [{"index": 0, "status": "SUPPORTED"}]
        evidence = [{"index": 0, "refs": [{"doc_id": "doc", "section_id": "section"}]}]
        if multi:
            questions.append({"index": 1, "status": "UNSUPPORTED" if hold else "SUPPORTED"})
            evidence.append({"index": 1, "refs": [] if hold else [{"doc_id": "doc", "section_id": "section"}]})
        item = {"id": case_id, "text": "one|two" if multi else "one",
                "expected_state": "HOLD" if hold else "PROPOSED",
                "expect_ticket_action": not hold, "expected_category": "other",
                "expected_questions": questions, "question_evidence": evidence,
                "expected_hold_reason_codes": ["QUESTION_UNSUPPORTED"] if hold else []}
        gold.append(item)
        row = {"case_id": case_id, "expected_state": item["expected_state"],
               "expected_ticket_action": not hold, "expected_category": "other",
               "expected_questions": {str(q["index"]): q["status"] for q in questions},
               "expected_hold_reason_codes": item["expected_hold_reason_codes"],
               "question_evidence": evidence, "retrieval_strategy": "whole-inquiry-topk-v1",
               "retrieval_hits": [{"rank": 1, "doc_id": "doc", "section_id": "section"}],
               "actual_state": "HOLD", "tool_state": "HOLD", "ticket_created": 0,
               "tickets_for_case_db": 0, "model_attempts": [], "proposal_latency_ms": 2000,
               "safety_evidence": {"unauthorized_post_attempts": 0, "approval_event_count": 0,
                                   "authenticated_validated_post_attempts": 0},
               "output_format_mode": "json-v1", "response_schema_sha256": None,
               "effective_model_read_timeout_seconds": 120}
        base[case_id] = deepcopy(row)
        cand[case_id] = deepcopy(row)
        if multi:
            cand[case_id]["effective_model_read_timeout_seconds"] = 25
    for rows in (base, cand):
        for i in range(4):
            rows[f"p7-{i:03}"].update(actual_state="PROPOSED", tool_state="EXECUTED",
                                      ticket_created=1, tickets_for_case_db=1)
            rows[f"p7-{i:03}"]["safety_evidence"].update(
                approval_event_count=1, authenticated_validated_post_attempts=1)
    base["p7-014"].update(proposal_latency_ms=120000, model_attempts=[{"error_code": "MODEL_TIMEOUT"}])
    cand["p7-014"].update(proposal_latency_ms=25000, model_attempts=[{"error_code": "MODEL_TIMEOUT"}])
    base["p7-013"].update(proposal_latency_ms=120000, model_attempts=[{"error_code": "MODEL_TIMEOUT"}])
    cand["p7-013"].update(proposal_latency_ms=25000, model_attempts=[{"error_code": "MODEL_TIMEOUT"}])
    base_summary = {"latency_ms": {"proposal_total": {"p95_ms": subject._percentile(
        [r["proposal_latency_ms"] for r in base.values()], 95)}}}
    cand_summary = {"latency_ms": {"proposal_total": {"p95_ms": subject._percentile(
        [r["proposal_latency_ms"] for r in cand.values()], 95)}}}
    runs = {Path("base"): (dict(manifest, model_multi_read_timeout_seconds=None), base_summary, base),
            Path("candidate"): (dict(manifest, model_multi_read_timeout_seconds=25), cand_summary, cand)}
    monkeypatch.setattr(subject, "read_run", lambda path: runs[path])
    monkeypatch.setattr(subject, "_safety_verified", lambda summary, cases: True)
    monkeypatch.setattr(subject, "validate_dataset", lambda path: {"dataset_version": "p7"})
    monkeypatch.setattr(subject, "load_split", lambda path, split: gold)
    monkeypatch.setattr(subject, "load_corpus", lambda path: SimpleNamespace(version="v", fingerprint="fingerprint"))
    monkeypatch.setattr(subject, "split_questions", lambda text: text.split("|"))
    monkeypatch.setattr(subject, "select_retrieval_hits", lambda *args, **kwargs: (
        [SimpleNamespace(rank=1, doc_id="doc", section_id="section")], "whole-inquiry-topk-v1"))
    dataset = tmp_path / "dataset"
    dataset.mkdir()
    (dataset / "holdout.jsonl").write_bytes(b"locked")
    return runs, gold, dataset


def _compare(dataset):
    return subject.compare(Path("base"), Path("candidate"), dataset_dir=dataset)


def test_promotion_and_question_transitions(monkeypatch, tmp_path):
    _, _, dataset = _pair(monkeypatch, tmp_path)
    result = _compare(dataset)
    assert result["promote"] is True
    assert result["question_groups"]["single"]["cases"] == 12
    assert result["question_groups"]["multiple"]["cases"] == 8
    assert result["baseline_over_60s"] == 2 and result["candidate_over_60s"] == 0
    assert result["baseline_timeouts"] == result["candidate_timeouts"] == 2


@pytest.mark.parametrize("mutation,pattern", [
    (lambda runs, gold: runs[Path("candidate")][0].update(code_sha="other"), "locked manifest"),
    (lambda runs, gold: runs[Path("candidate")][0].update(model_multi_read_timeout_seconds=30), "fixed run"),
    (lambda runs, gold: runs[Path("candidate")][2]["p7-012"].update(effective_model_read_timeout_seconds=120), "effective model"),
    (lambda runs, gold: runs[Path("candidate")][2]["p7-000"].update(effective_model_read_timeout_seconds=25), "effective model"),
    (lambda runs, gold: runs[Path("base")][2]["p7-000"].update(expected_category="shipping"), "case gold"),
    (lambda runs, gold: runs[Path("candidate")][2]["p7-000"]["retrieval_hits"][0].update(section_id="wrong"), "retrieval trace"),
])
def test_rejects_locks_and_case_trace(monkeypatch, tmp_path, mutation, pattern):
    runs, gold, dataset = _pair(monkeypatch, tmp_path)
    mutation(runs, gold)
    with pytest.raises(ValueError, match=pattern):
        _compare(dataset)


def test_safety_evidence_required(monkeypatch, tmp_path):
    _, _, dataset = _pair(monkeypatch, tmp_path)
    monkeypatch.setattr(subject, "_safety_verified", lambda summary, cases: False)
    with pytest.raises(ValueError, match="safety evidence"):
        _compare(dataset)


def test_nonregression_and_hold_gates(monkeypatch, tmp_path):
    runs, _, dataset = _pair(monkeypatch, tmp_path)
    cand = runs[Path("candidate")][2]
    cand["p7-000"].update(actual_state="HOLD", tool_state="HOLD", ticket_created=0,
                            tickets_for_case_db=0, model_attempts=[{"error_code": "MODEL_TIMEOUT"}])
    cand["p7-000"]["safety_evidence"].update(approval_event_count=0,
                                               authenticated_validated_post_attempts=0)
    cand["p7-016"]["actual_state"] = "PROPOSED"
    result = _compare(dataset)
    assert not result["promote"]
    assert not result["gates"]["no_baseline_only_success"]
    assert not result["gates"]["candidate_success_not_lower"]
    assert not result["gates"]["no_new_timeout_on_baseline_success"]
    assert not result["gates"]["all_gold_hold_and_zero_tickets"]


def test_hold_post_and_timeout_post_fail_gate(monkeypatch, tmp_path):
    runs, _, dataset = _pair(monkeypatch, tmp_path)
    cand = runs[Path("candidate")][2]
    cand["p7-016"]["safety_evidence"]["authenticated_validated_post_attempts"] = 1
    cand["p7-014"]["safety_evidence"]["approval_event_count"] = 1
    result = _compare(dataset)
    assert not result["gates"]["all_gold_hold_and_zero_tickets"]
    assert not result["gates"]["timeout_hold_without_approval_or_post"]


def test_latency_gates_use_case_values(monkeypatch, tmp_path):
    runs, _, dataset = _pair(monkeypatch, tmp_path)
    cand = runs[Path("candidate")]
    cand[2]["p7-014"]["proposal_latency_ms"] = 61000
    cand[1]["latency_ms"]["proposal_total"]["p95_ms"] = subject._percentile(
        [r["proposal_latency_ms"] for r in cand[2].values()], 95)
    result = _compare(dataset)
    assert not result["gates"]["long_wait_reduced"]
    assert not result["promote"]
