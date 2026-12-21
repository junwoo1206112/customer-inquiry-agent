"""P8.6 controls preserve product state and isolate overlapping gate failures."""

from __future__ import annotations

import copy
import json
from dataclasses import replace

import pytest

from app.corpus import RetrievalHit, load_corpus
from app.evaluate import should_auto_approve_evaluation
from app.gate import evaluate_proposal
from app.gate_counterfactuals import diagnose_gate_counterfactuals
from tests.conftest import CORPUS_SRC, valid_response


def _scenario():
    question = "배송 조회와 지연은 어떻게 확인하나요?"
    corpus = load_corpus(CORPUS_SRC)
    tracking = next(hit for hit in corpus.search(question, top_k=len(corpus.sections))
                    if hit.section_id == "tracking")
    account = corpus.get_section("faq-account-001", "account-withdraw")
    assert account is not None
    hits = [replace(tracking, rank=1), RetrievalHit(
        rank=2, score=0.0, doc_id=account.doc_id, doc_version=account.doc_version,
        section_id=account.section_id, section_title=account.title, quote=account.text,
    )]
    payload = valid_response("faq-shipping-001", "tracking", question_text=question, ref="D1")
    payload["citations"].append({"id": "c2", "ref": "D2", "quote": account.text})
    payload["questions"][0]["citation_ids"].append("c2")
    payload["draft"] += " 내일 배송됩니다."
    gate = evaluate_proposal(parsed=payload, model_error=None, model_error_detail=None,
                             raw_text=None, inquiry_text=question, questions=[question],
                             hits=hits, corpus=corpus)
    return question, corpus, hits, payload, gate


def test_one_factor_controls_leave_other_hold_and_combined_pass_is_only_virtual():
    question, corpus, hits, payload, gate = _scenario()
    original = copy.deepcopy(payload)
    assert gate.gate_status == "HOLD"
    actual_codes = sorted({reason["code"] for reason in gate.reasons})
    assert actual_codes == ["CITATION_NOT_APPLICABLE", "DRAFT_CITATION_MISMATCH"]
    result = diagnose_gate_counterfactuals(
        payload=payload, enriched_citations=gate.citations, actual_state="HOLD",
        actual_reason_codes=actual_codes, inquiry_text=question, questions=[question],
        hits=hits, corpus=corpus,
    )
    assert payload == original
    assert result["availability"] == "evaluated" and result["diagnostic_only"] is True
    assert result["variants"]["citation_pruned"] == {
        "gate_status": "HOLD", "reason_codes": ["DRAFT_CITATION_MISMATCH"],
        "removed_citation_count": 1,
    }
    assert result["variants"]["neutral_draft"] == {
        "gate_status": "HOLD", "reason_codes": ["CITATION_NOT_APPLICABLE"],
        "removed_citation_count": 0,
    }
    assert result["variants"]["both"] == {
        "gate_status": "PASS", "reason_codes": [], "removed_citation_count": 1,
    }
    assert question not in json.dumps(result, ensure_ascii=False)
    assert "account-withdraw" not in json.dumps(result, ensure_ascii=False)


def test_unavailable_and_mismatched_baseline_fail_closed():
    question, corpus, hits, payload, gate = _scenario()
    unavailable = diagnose_gate_counterfactuals(
        payload=None, enriched_citations=[], actual_state="HOLD",
        actual_reason_codes=["MODEL_TIMEOUT"], inquiry_text=question,
        questions=[question], hits=hits, corpus=corpus,
    )
    assert unavailable == {"availability": "unavailable", "diagnostic_only": True,
                           "variants": None}
    with pytest.raises(ValueError, match="baseline mismatch"):
        diagnose_gate_counterfactuals(
            payload=payload, enriched_citations=gate.citations, actual_state="PROPOSED",
            actual_reason_codes=[], inquiry_text=question, questions=[question],
            hits=hits, corpus=corpus,
        )


def test_diagnostic_mode_suppresses_auto_approval_even_on_product_pass():
    assert should_auto_approve_evaluation(
        expected_state="PROPOSED", actual_state="PROPOSED", diagnose_counterfactuals=False,
    ) is True
    assert should_auto_approve_evaluation(
        expected_state="PROPOSED", actual_state="PROPOSED", diagnose_counterfactuals=True,
    ) is False
    assert should_auto_approve_evaluation(
        expected_state="PROPOSED", actual_state="HOLD", diagnose_counterfactuals=True,
    ) is False
