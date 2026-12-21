from scripts.probe_p811_stream_completion import is_complete_json_object


def test_complete_object_requires_exact_end():
    assert is_complete_json_object(' {"text":"a } b","nested":{"x":1}} \n')
    assert not is_complete_json_object('{"text":"unfinished')
    assert not is_complete_json_object('{"ok":true} trailing')
    assert not is_complete_json_object('[1,2]')
