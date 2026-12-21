from scripts.probe_p812_multi_schema import meets_probe_constraints


def test_probe_constraints_reject_missing_and_oversize():
    value = {"category": "shipping", "questions": [
        {"index": 0, "text": "q1", "status": "SUPPORTED", "citation_ids": ["c1"]},
        {"index": 1, "text": "q2", "status": "SUPPORTED", "citation_ids": ["c2"]}],
        "citations": [{"id": "c1", "ref": "D1", "quote": "a"},
                      {"id": "c2", "ref": "D2", "quote": "b"}],
        "draft": "a b", "ticket_action": {"command": "create_ticket", "category": "shipping", "summary": "s"}}
    assert meets_probe_constraints(value, ["q1", "q2"], {"D1", "D2"})
    assert not meets_probe_constraints({**value, "draft": "x" * 501}, ["q1", "q2"], {"D1", "D2"})
    assert not meets_probe_constraints({**value, "citations": [] , "unexpected": True}, ["q1", "q2"], {"D1", "D2"})
    assert not meets_probe_constraints({**value, "category": []}, ["q1", "q2"], {"D1", "D2"})
