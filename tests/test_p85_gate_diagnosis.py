"""Controlled synthetic proposals isolate gate reasons from retrieval gold."""

from __future__ import annotations

import copy
import json
from dataclasses import replace

from app.corpus import RetrievalHit, load_corpus
from app.evaluate import diagnostic_draft_mismatch_kinds, score_question_citations
from app.gate import evaluate_proposal
from tests.conftest import CORPUS_SRC, valid_response

QUESTION = "배송 조회와 지연은 어떻게 확인하나요?"


def _gate(parsed, hits, corpus):
    return evaluate_proposal(
        parsed=parsed, model_error=None, model_error_detail=None, raw_text=None,
        inquiry_text=QUESTION, questions=[QUESTION], hits=hits, corpus=corpus,
    )


def test_controlled_citation_draft_and_action_failures_are_distinct():
    corpus = load_corpus(CORPUS_SRC)
    all_hits = corpus.search(QUESTION, top_k=len(corpus.sections))
    tracking = next(hit for hit in all_hits if hit.section_id == "tracking")
    account = corpus.get_section("faq-account-001", "account-withdraw")
    assert account is not None
    hits = [replace(tracking, rank=1), RetrievalHit(
        rank=2, score=0.0, doc_id=account.doc_id, doc_version=account.doc_version,
        section_id=account.section_id, section_title=account.title, quote=account.text,
    )]
    base = valid_response("faq-shipping-001", "tracking", question_text=QUESTION, ref="D1")
    assert _gate(base, hits, corpus).gate_status == "PASS"

    inapplicable = copy.deepcopy(base)
    inapplicable["citations"].append({
        "id": "c2", "ref": "D2", "quote": account.text,
    })
    inapplicable["questions"][0]["citation_ids"].append("c2")
    gate = _gate(inapplicable, hits, corpus)
    assert gate.gate_status == "HOLD"
    assert {reason["code"] for reason in gate.reasons} == {"CITATION_NOT_APPLICABLE"}
    assert [citation["valid"] for citation in gate.citations] == [True, False]

    draft = copy.deepcopy(base)
    draft["draft"] += " 내일 배송됩니다."
    gate = _gate(draft, hits, corpus)
    assert gate.gate_status == "HOLD"
    assert {reason["code"] for reason in gate.reasons} == {"DRAFT_CITATION_MISMATCH"}
    assert diagnostic_draft_mismatch_kinds(gate.reasons) == [
        {"question_index": 0, "kind": "sensitive_claim"}
    ]

    no_action = copy.deepcopy(base)
    no_action["ticket_action"] = None
    gate = _gate(no_action, hits, corpus)
    assert gate.gate_status == "HOLD"
    assert {reason["code"] for reason in gate.reasons} == {"NO_TICKET_ACTION"}


def test_gate_validity_is_not_question_gold_and_unknown_reason_is_sanitized():
    corpus = load_corpus(CORPUS_SRC)
    hits = corpus.search(QUESTION, top_k=3)
    delivery = next(hit for hit in hits if hit.section_id == "delay")
    proposal = valid_response(
        delivery.doc_id, delivery.section_id, question_text=QUESTION, ref=f"D{delivery.rank}",
    )
    gate = _gate(proposal, hits, corpus)
    assert gate.gate_status == "PASS"
    assert gate.citations[0]["valid"] is True
    scored = score_question_citations(
        {"0": [{"doc_id": delivery.doc_id, "section_id": delivery.section_id, "valid": True}]},
        [{"index": 0, "refs": [{"doc_id": "faq-shipping-001", "section_id": "tracking"}]}],
        corpus, QUESTION,
    )
    assert scored["appropriate"] == 0 and scored["presented"] == 1

    poisoned = diagnostic_draft_mismatch_kinds([
        {"code": "DRAFT_CITATION_MISMATCH", "message": "PRIVATE_DRAFT_AND_TOKEN", "question_index": 0}
    ])
    assert poisoned == [{"question_index": 0, "kind": "unknown"}]
    assert "PRIVATE" not in json.dumps(poisoned)
