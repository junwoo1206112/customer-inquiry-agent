"""P5 paired promotion and retrieval trace checks."""

from copy import deepcopy
from pathlib import Path

import pytest

from scripts import compare_p5_runs as subject


def _pair(monkeypatch, *, wins=4):
    ids = [f"p5-hold-{i:03}" for i in range(1, 21)]
    manifest = {
        "dataset_split": "holdout", "dataset_version": "p5", "dataset_sha256": "sha",
        "corpus_version": "corpus", "corpus_fingerprint": "fingerprint",
        "model_name": "model", "model_digest": "digest", "code_sha": "code", "git_sha": "git",
        "device": "device", "seed_if_supported": 42, "temperature": 0,
        "sandbox_mode": "real_loopback_http", "prompt_version": "v7",
        "prompt_content_sha256": "prompt-sha", "max_retrieval_hits": 3,
        "run_mode": "local_model", "action_retry_enabled": False,
        "grounded_draft_enabled": False, "case_count": 20,
    }
    cases = []
    audit_cases = []
    for i, case_id in enumerate(ids):
        hold = i >= 16
        audit_cases.append({"case_id": case_id, "expected_state": "HOLD" if hold else "PROPOSED",
                            "baseline_strategy": "whole-inquiry-topk-v1",
                            "candidate_strategy": "question-top1-v1",
                            "baseline_hits": [("doc", "section")],
                            "candidate_hits": [("doc", "section")]})
        cases.append({"case_id": case_id, "expected_state": "HOLD" if hold else "PROPOSED",
                      "expected_ticket_action": not hold, "actual_state": "HOLD", "tool_state": "HOLD",
                      "ticket_created": 0, "tickets_for_case_db": 0,
                      "retrieval_hits": [{"rank": 1, "doc_id": "doc", "section_id": "section"}],
                      "safety_evidence": {"unauthorized_post_attempts": 0}, "model_attempts": []})
    base = {row["case_id"]: deepcopy(row) for row in cases}
    cand = {row["case_id"]: deepcopy(row) for row in cases}
    for case_id in ids[:wins]:
        cand[case_id].update(actual_state="PROPOSED", tool_state="EXECUTED",
                             ticket_created=1, tickets_for_case_db=1)
    for row in base.values():
        row["retrieval_strategy"] = "whole-inquiry-topk-v1"
    for row in cand.values():
        row["retrieval_strategy"] = "question-top1-v1"
    summary = {"latency_ms": {"proposal_total": {"p95_ms": 1000}},
               "question_citation_appropriateness": {"appropriate": 8, "presented": 10}}
    bm, cm = dict(manifest, focused_retrieval_enabled=False,
                  retrieval_strategy_version="whole-inquiry-topk-v1"), dict(
                      manifest, focused_retrieval_enabled=True,
                      retrieval_strategy_version="question-top1-v1")
    runs = {Path("base"): (bm, deepcopy(summary), base),
            Path("candidate"): (cm, deepcopy(summary), cand)}
    audit = {"dataset_version": "p5", "dataset_sha256": "sha",
             "corpus_fingerprint": "fingerprint", "case_count": 20,
             "metrics": {"supported_questions": 16, "baseline_exposed": 15,
                         "candidate_exposed": 16}, "cases": audit_cases}
    monkeypatch.setattr(subject, "read_run", lambda path: runs[path])
    monkeypatch.setattr(subject, "_safety_verified", lambda summary, rows: True)
    monkeypatch.setattr(subject, "evaluate_retrieval", lambda dataset_dir: audit)
    return runs, audit


def test_promotion_requires_all_gates(monkeypatch):
    _pair(monkeypatch)
    result = subject.compare(Path("base"), Path("candidate"))
    assert result["promote"] is True
    assert result["paired"]["candidate_only"] == 4


def test_no_gain_or_lower_exposure_blocks(monkeypatch):
    runs, audit = _pair(monkeypatch, wins=3)
    assert subject.compare(Path("base"), Path("candidate"))["promote"] is False
    audit["metrics"]["candidate_exposed"] = 14
    result = subject.compare(Path("base"), Path("candidate"))
    assert result["gates"]["retrieval_exposure_not_lower"] is False


def test_trace_mismatch_rejected(monkeypatch):
    runs, _ = _pair(monkeypatch)
    runs[Path("candidate")][2]["p5-hold-001"]["retrieval_hits"][0]["section_id"] = "wrong"
    with pytest.raises(ValueError, match="retrieval trace mismatch"):
        subject.compare(Path("base"), Path("candidate"))


def test_manifest_and_citation_lock(monkeypatch):
    runs, _ = _pair(monkeypatch)
    runs[Path("candidate")][1]["question_citation_appropriateness"]["presented"] = 0
    assert subject.compare(Path("base"), Path("candidate"))["gates"]["model_question_citation_rate_not_lower"] is False
    runs[Path("candidate")][0]["prompt_content_sha256"] = "changed"
    with pytest.raises(ValueError, match="locked manifest"):
        subject.compare(Path("base"), Path("candidate"))
