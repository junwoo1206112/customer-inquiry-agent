from copy import deepcopy

from app.corpus import load_corpus
from app.evaluate import load_split
from app.gate import evaluate_proposal
from app.per_question import compose_question_proposals
from app.retrieval import select_retrieval_hits
from app.text import split_questions
from tests.conftest import CORPUS_SRC, valid_response


def _fixture():
    corpus = load_corpus(CORPUS_SRC)
    case = next(row for row in load_split(CORPUS_SRC.parent / "datasets_p82", "dev")
                if row["id"] == "dev-021")
    questions = split_questions(case["text"])
    hits, _ = select_retrieval_hits(corpus, case["text"], questions,
                                   focused=True, top_k=3)
    components = [valid_response(hit.doc_id, hit.section_id,
                                 question_text=question, ref="D1")
                  for question, hit in zip(questions, hits, strict=True)]
    return corpus, case, questions, hits, components


def _gate(corpus, case, questions, hits, payload, segments):
    return evaluate_proposal(parsed=payload, model_error=None, model_error_detail=None,
                             raw_text=None, inquiry_text=case["text"], questions=questions,
                             hits=hits, corpus=corpus, trusted_draft_segments=segments)


def test_composition_preserves_per_question_grounding_and_citation_refs():
    corpus, case, questions, hits, components = _fixture()
    payload, segments = compose_question_proposals(components, questions, hits)
    assert [item["ref"] for item in payload["citations"]] == ["D1", "D2"]
    assert len({item["id"] for item in payload["citations"]}) == 2
    assert _gate(corpus, case, questions, hits, payload, segments).gate_status == "PASS"
    tampered = _gate(corpus, case, questions, hits, payload, [segments[1], segments[0]])
    assert tampered.gate_status == "HOLD"
    assert "SCHEMA_INVALID" in {reason["code"] for reason in tampered.reasons}


def test_second_question_cannot_borrow_first_question_sensitive_claim():
    corpus, case, questions, hits, components = _fixture()
    components = deepcopy(components)
    components[1]["draft"] += " 결제 후 3일 이내 완료됩니다."
    payload, segments = compose_question_proposals(components, questions, hits)
    gate = _gate(corpus, case, questions, hits, payload, segments)
    assert gate.gate_status == "HOLD"
    assert "DRAFT_CITATION_MISMATCH" in {reason["code"] for reason in gate.reasons}
