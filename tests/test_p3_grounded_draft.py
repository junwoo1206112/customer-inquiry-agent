"""The P3 draft option changes only the model instruction and provenance."""

from dataclasses import replace

from app.config import Settings
from app.providers import OllamaProvider, build_messages, prompt_content_sha256


def test_grounded_draft_prompt_is_opt_in_and_versioned():
    base = Settings()
    assert base.model_grounded_draft is False
    original = build_messages(inquiry_text="배송 기간은?", questions=["배송 기간은?"], hits=[])
    candidate = build_messages(
        inquiry_text="배송 기간은?", questions=["배송 기간은?"], hits=[], grounded_draft=True
    )
    assert original[0]["content"] != candidate[0]["content"]
    assert "인용" in candidate[0]["content"]
    assert "그대로" in candidate[0]["content"]
    assert prompt_content_sha256() != prompt_content_sha256(include_grounded=True)
    assert OllamaProvider(base).prompt_version == base.prompt_version
    assert OllamaProvider(replace(base, model_grounded_draft=True)).prompt_version.endswith(
        "+grounded-draft-v1"
    )
