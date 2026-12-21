from scripts.probe_p813_per_question import single_response_shape


def test_single_response_shape_requires_matching_question_and_ref():
    value = {"category": "shipping", "questions": [
        {"index": 0, "text": "q", "status": "SUPPORTED", "citation_ids": ["c1"]}],
        "citations": [{"id": "c1", "ref": "D1", "quote": "a"}],
        "draft": "a", "ticket_action": None}
    assert single_response_shape(value, "q", "D1")
    assert not single_response_shape(value, "different", "D1")
    assert not single_response_shape(value, "q", "D2")
