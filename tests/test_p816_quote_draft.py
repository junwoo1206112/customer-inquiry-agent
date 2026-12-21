from copy import deepcopy

import pytest

from app.per_question import compose_question_proposals
from tests.test_p814_composition_gate import _fixture, _gate


def test_exact_quote_draft_uses_selected_evidence_and_keeps_original_gate():
    corpus, case, questions, hits, components = _fixture()
    components[1]["draft"] += " 결제 후 3일 이내 완료됩니다."
    payload, segments = compose_question_proposals(components, questions, hits, quote_draft=True)
    assert segments[1] == components[1]["citations"][0]["quote"]
    assert "결제 후 3일" not in payload["draft"]
    assert _gate(corpus, case, questions, hits, payload, segments).gate_status == "PASS"
    invalid = deepcopy(components)
    invalid[1]["citations"][0]["quote"] = "근거 문서에 없는 3일 이내 처리됩니다."
    bad_payload, bad_segments = compose_question_proposals(invalid, questions, hits, quote_draft=True)
    assert _gate(corpus, case, questions, hits, bad_payload, bad_segments).gate_status == "HOLD"


def test_exact_quote_draft_refuses_missing_citation_id():
    _, _, questions, hits, components = _fixture()
    components[0]["questions"][0]["citation_ids"] = ["unknown"]
    with pytest.raises(ValueError, match="unknown ID"):
        compose_question_proposals(components, questions, hits, quote_draft=True)
