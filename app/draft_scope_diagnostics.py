"""Development-only lexical scope check for the original model draft."""

from __future__ import annotations

from typing import Any

from app.gate import _unsupported_sensitive_claims

_KINDS = ("other_question_support", "unreferenced_support", "no_valid_support")


def classify_draft_claim_scope(
    *, payload: dict[str, Any] | None, enriched_citations: list[dict[str, Any]],
) -> dict[str, Any]:
    """Count unsupported-for-question sensitive sentences without storing them."""
    if payload is None:
        return {"availability": "unavailable", "diagnostic_only": True, "by_question": None}

    valid = {citation["id"]: citation["quote"] for citation in enriched_citations
             if citation.get("valid") is True and isinstance(citation.get("id"), str)
             and isinstance(citation.get("quote"), str)}
    referenced = {citation_id for question in payload["questions"]
                  for citation_id in question["citation_ids"]}
    unreferenced_quotes = [quote for citation_id, quote in valid.items()
                           if citation_id not in referenced]
    by_question = []
    for question in payload["questions"]:
        if question["status"] != "SUPPORTED":
            continue
        own_ids = set(question["citation_ids"])
        own_quotes = [valid[citation_id] for citation_id in own_ids if citation_id in valid]
        other_quotes = [valid[citation_id] for other in payload["questions"]
                        if other["index"] != question["index"] and other["status"] == "SUPPORTED"
                        for citation_id in set(other["citation_ids"]) - own_ids
                        if citation_id in valid]
        counts = {kind: 0 for kind in _KINDS}
        for sentence in _unsupported_sensitive_claims(payload["draft"], own_quotes):
            if not _unsupported_sensitive_claims(sentence, other_quotes):
                counts["other_question_support"] += 1
            elif not _unsupported_sensitive_claims(sentence, unreferenced_quotes):
                counts["unreferenced_support"] += 1
            else:
                counts["no_valid_support"] += 1
        by_question.append({"index": question["index"], "counts": counts})
    return {"availability": "evaluated", "diagnostic_only": True,
            "by_question": sorted(by_question, key=lambda item: item["index"])}
