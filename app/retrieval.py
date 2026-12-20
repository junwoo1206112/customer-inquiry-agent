"""Select bounded evidence snapshots for a proposal."""

from __future__ import annotations

from dataclasses import replace

from app.corpus import Corpus, RetrievalHit


def select_retrieval_hits(
    corpus: Corpus,
    inquiry_text: str,
    questions: list[str],
    *,
    focused: bool,
    top_k: int,
) -> tuple[list[RetrievalHit], str]:
    """Return one stable ranked snapshot and the strategy used to select it."""
    if focused and 1 <= len(questions) <= min(3, top_k):
        selected: list[RetrievalHit] = []
        seen: set[tuple[str, str, str]] = set()
        for question in questions:
            first = corpus.search(question, top_k=1)
            if not first:
                break
            hit = first[0]
            key = (hit.doc_id, hit.section_id, hit.doc_version)
            if key not in seen:
                seen.add(key)
                selected.append(replace(hit, rank=len(selected) + 1))
        else:
            return selected, "question-top1-v1"
        return corpus.search(inquiry_text, top_k=top_k), "whole-inquiry-fallback-v1"
    if focused:
        return corpus.search(inquiry_text, top_k=top_k), "whole-inquiry-fallback-v1"
    return corpus.search(inquiry_text, top_k=top_k), "whole-inquiry-topk-v1"
