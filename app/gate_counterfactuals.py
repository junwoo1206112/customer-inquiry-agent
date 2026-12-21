"""Development-only gate replays of one real product proposal."""

from __future__ import annotations

import copy
from typing import Any

from app.corpus import Corpus, RetrievalHit
from app.gate import GateResult, evaluate_proposal

_CODES = frozenset({
    "INSTRUCTION_IN_INPUT", "POLICY_CONFLICT", "SCHEMA_INVALID", "CITATION_UNKNOWN",
    "CITATION_NOT_APPLICABLE", "CITATION_QUOTE_MISMATCH", "CITATION_VERSION_MISMATCH",
    "QUESTION_COVERAGE_MISMATCH", "QUESTION_UNSUPPORTED", "QUESTION_UNCERTAIN",
    "NO_CITATIONS_FOR_SUPPORTED", "DRAFT_CITATION_MISMATCH", "NO_TICKET_ACTION",
    "TICKET_ACTION_INVALID",
})
_NEUTRAL_DRAFT = "안내"


def _codes(gate: GateResult) -> list[str]:
    return sorted({code if code in _CODES else "UNKNOWN" for reason in gate.reasons
                   if isinstance(code := reason.get("code"), str)})


def diagnose_gate_counterfactuals(
    *,
    payload: dict[str, Any] | None,
    enriched_citations: list[dict[str, Any]],
    actual_state: str,
    actual_reason_codes: list[str],
    inquiry_text: str,
    questions: list[str],
    hits: list[RetrievalHit],
    corpus: Corpus,
) -> dict[str, Any]:
    """Replay the gate without persisting model content or changing product state."""
    if payload is None:
        return {"availability": "unavailable", "diagnostic_only": True, "variants": None}

    def replay(candidate: dict[str, Any]) -> GateResult:
        return evaluate_proposal(
            parsed=candidate, model_error=None, model_error_detail=None, raw_text=None,
            inquiry_text=inquiry_text, questions=questions, hits=hits, corpus=corpus,
        )

    baseline = replay(payload)
    expected_status = "PASS" if actual_state == "PROPOSED" else "HOLD"
    if baseline.gate_status != expected_status or _codes(baseline) != sorted(
        code if code in _CODES else "UNKNOWN" for code in set(actual_reason_codes)
    ):
        raise ValueError("gate counterfactual baseline mismatch")

    invalid_ids = {item.get("id") for item in enriched_citations if item.get("valid") is False}
    if len(enriched_citations) != len(payload.get("citations", [])):
        raise ValueError("gate counterfactual citation snapshot mismatch")

    variants: dict[str, dict[str, Any]] = {}
    for name in ("citation_pruned", "neutral_draft", "both"):
        candidate = copy.deepcopy(payload)
        removed = 0
        if name in {"citation_pruned", "both"}:
            original_count = len(candidate["citations"])
            candidate["citations"] = [citation for citation in candidate["citations"]
                                      if citation["id"] not in invalid_ids]
            removed = original_count - len(candidate["citations"])
            for question in candidate["questions"]:
                question["citation_ids"] = [citation_id for citation_id in question["citation_ids"]
                                            if citation_id not in invalid_ids]
        if name in {"neutral_draft", "both"}:
            candidate["draft"] = _NEUTRAL_DRAFT
        gate = replay(candidate)
        variants[name] = {
            "gate_status": gate.gate_status,
            "reason_codes": _codes(gate),
            "removed_citation_count": removed,
        }
    return {"availability": "evaluated", "diagnostic_only": True, "variants": variants}
