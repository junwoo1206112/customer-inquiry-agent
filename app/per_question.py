"""Optional server composition of independent local model question proposals."""

from __future__ import annotations

import time
import uuid
from dataclasses import replace
from typing import Any

from pydantic import ValidationError

from app.config import Settings
from app.corpus import Corpus, RetrievalHit
from app.models import ModelProposal
from app.providers import CompositionComponentFact, CompositionDiagnostic, ModelCallResult, OllamaProvider


class CompositionError(ValueError):
    """Fixed failure stage; exception text is never included in diagnostic metadata."""

    def __init__(self, stage: str, message: str, question_index: int | None = None) -> None:
        super().__init__(message)
        self.stage = stage
        self.question_index = question_index


def component_facts(components: list[dict[str, Any]], hits: list[RetrievalHit],
                    corpus: Corpus) -> tuple[CompositionComponentFact, ...]:
    """Classify every generated component, including those after the first composition error."""
    facts: list[CompositionComponentFact] = []
    first_category: str | None = None
    for index, raw in enumerate(components[:3]):
        try:
            proposal = ModelProposal.model_validate(raw)
        except (ValidationError, ValueError, TypeError):
            facts.append(CompositionComponentFact("unknown", "unknown", "unknown", "unknown", "unknown"))
            continue
        if index == 0:
            first_category = proposal.category
        action = proposal.ticket_action
        section = corpus.get_section(hits[index].doc_id, hits[index].section_id) if index < len(hits) else None
        facts.append(CompositionComponentFact(
            status=proposal.questions[0].status if len(proposal.questions) == 1 else "unknown",
            action_state=("absent" if action is None else "matching" if action.category == proposal.category
                          else "mismatched"),
            category_relation=("same" if proposal.category == first_category else "different")
            if first_category is not None else "unknown",
            evidence_category_relation=("same" if proposal.category == section.document_category else "different")
            if section is not None else "unknown",
            selected_citation=("yes" if proposal.questions[0].citation_ids else "no")
            if len(proposal.questions) == 1 else "unknown",
        ))
    return tuple(facts)


def compose_question_proposals(
    components: list[dict[str, Any]], questions: list[str], hits: list[RetrievalHit],
    *, quote_draft: bool = False,
) -> tuple[dict[str, Any], list[str]]:
    """Merge validated subproposals, preserving their evidence and draft scope."""
    if len(components) != len(questions) or len(questions) < 2:
        raise CompositionError("question_coverage", "question component count mismatch")
    categories: set[str] = set()
    merged_questions: list[dict[str, Any]] = []
    citations: list[dict[str, Any]] = []
    drafts: list[str] = []
    summaries: list[str] = []
    all_supported = True
    for index, (raw, question, hit) in enumerate(zip(components, questions, hits, strict=True)):
        try:
            proposal = ModelProposal.model_validate(raw)
        except ValidationError as exc:
            raise CompositionError("component_schema", "invalid question component", index) from exc
        if (len(proposal.questions) != 1 or proposal.questions[0].index != 0
                or proposal.questions[0].text != question):
            raise CompositionError("question_coverage", "single question coverage mismatch", index)
        categories.add(proposal.category)
        if len(categories) != 1:
            raise CompositionError("category_mismatch", "question categories differ", index)
        if any(citation.ref != "D1" for citation in proposal.citations):
            raise CompositionError("citation_contract", "subproposal cited an unknown hit", index)
        rename = {citation.id: f"q{index + 1}_{citation.id}" for citation in proposal.citations}
        if len(rename) != len(proposal.citations):
            raise CompositionError("citation_contract", "duplicate subproposal citation IDs", index)
        citations.extend({"id": rename[citation.id], "ref": f"D{hit.rank}",
                          "quote": citation.quote} for citation in proposal.citations)
        item = proposal.questions[0]
        merged_questions.append({"index": index, "text": question, "status": item.status,
                                 "citation_ids": [rename.get(cid, f"q{index + 1}_unknown")
                                                  for cid in item.citation_ids]})
        if quote_draft and item.status == "SUPPORTED":
            if not item.citation_ids or len(item.citation_ids) != len(set(item.citation_ids)):
                raise CompositionError("citation_contract", "exact quote draft requires unique selected citations", index)
            by_id = {citation.id: citation for citation in proposal.citations}
            if any(cid not in by_id for cid in item.citation_ids):
                raise CompositionError("citation_contract", "exact quote draft cited an unknown ID", index)
            drafts.append(" ".join(by_id[cid].quote for cid in item.citation_ids))
        else:
            drafts.append(proposal.draft)
        if item.status == "SUPPORTED":
            if proposal.ticket_action is None or proposal.ticket_action.category != proposal.category:
                raise CompositionError("action_contract", "supported subproposal omitted a valid action", index)
            summaries.append(proposal.ticket_action.summary)
        else:
            all_supported = False
    if len("\n".join(drafts)) > 2000:
        raise CompositionError("composition_limits", "combined draft too long")
    summary = " / ".join(summaries)
    if all_supported and len(summary) > 120:
        raise CompositionError("composition_limits", "combined action summary too long")
    category = components[0]["category"]
    combined = {
        "category": category,
        "questions": merged_questions,
        "citations": citations,
        "draft": "\n".join(drafts),
        "ticket_action": {"command": "create_ticket", "category": category,
                          "summary": summary} if all_supported else None,
    }
    try:
        ModelProposal.model_validate(combined)
    except ValidationError as exc:
        raise CompositionError("combined_schema", "invalid combined proposal") from exc
    return combined, drafts


class PerQuestionOllamaProvider:
    """Default-off candidate; all composed output still passes the product gate."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.model_name = settings.ollama_model

    def propose(self, *, inquiry_id: str, inquiry_text: str, questions: list[str],
                hits: list[RetrievalHit], corpus: Corpus) -> ModelCallResult:
        if len(questions) == 1:
            return OllamaProvider(self.settings).propose(
                inquiry_id=inquiry_id, inquiry_text=inquiry_text,
                questions=questions, hits=hits, corpus=corpus)
        started = time.perf_counter()
        call_id = "compose-" + uuid.uuid4().hex[:16]
        prompt_version = self.settings.prompt_version + "+per-question-v1" + (
            "+grounded-draft-v1" if self.settings.model_grounded_draft else "") + (
            "+quote-draft-v1" if self.settings.model_quote_draft else "")
        digests: list[str] = []
        components: list[dict[str, Any]] = []
        selected_hits: list[RetrievalHit] = []

        def result(*, parsed: dict[str, Any] | None = None,
                   drafts: list[str] | None = None, error_code: str | None = None,
                   error_detail: str | None = None, stage: str = "complete",
                   question_index: int | None = None) -> ModelCallResult:
            digest = digests[0] if digests and len(set(digests)) == 1 else "unverified"
            return ModelCallResult(
                call_id=call_id, model_name=self.model_name, model_digest=digest,
                prompt_version=prompt_version, parsed=parsed, raw_text=None,
                error_code=error_code, error_detail=error_detail,
                latency_ms=(time.perf_counter() - started) * 1000,
                trusted_draft_segments=drafts,
                composition_diagnostic=(CompositionDiagnostic(
                    stage, question_index, component_facts(components, selected_hits, corpus))
                                        if self.settings.model_phase_diagnostics else None),
            )

        if (not self.settings.focused_retrieval or not 2 <= len(questions) <= 3
                or len(hits) != len(questions)):
            return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 검색 구성이 맞지 않습니다.",
                          stage="configuration")
        for index, question in enumerate(questions):
            remaining = self.settings.model_timeout_seconds - (time.perf_counter() - started)
            if remaining <= 0:
                return result(error_code="MODEL_TIMEOUT", error_detail="질문별 모델 전체 제한 초과",
                              stage="inner_timeout", question_index=index)
            first = corpus.search(question, top_k=1)
            if len(first) != 1:
                return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 근거를 찾지 못했습니다.",
                              stage="retrieval_empty", question_index=index)
            matched = next((hit for hit in hits if (hit.doc_id, hit.section_id, hit.doc_version)
                            == (first[0].doc_id, first[0].section_id, first[0].doc_version)), None)
            if matched is None:
                return result(error_code="MODEL_INVALID_JSON", error_detail="검색 스냅샷이 일치하지 않습니다.",
                              stage="retrieval_snapshot", question_index=index)
            inner = OllamaProvider(replace(self.settings, model_timeout_seconds=remaining,
                                           model_structured_output=True))
            call = inner.propose(inquiry_id=inquiry_id, inquiry_text=question,
                                 questions=[question], hits=[replace(matched, rank=1)], corpus=corpus)
            digests.append(call.model_digest)
            if call.error_code or call.parsed is None:
                parse_outcome = call.phase_diagnostic.parse_outcome if call.phase_diagnostic else None
                stage = ("inner_timeout" if call.error_code == "MODEL_TIMEOUT" else
                         "inner_missing_content" if parse_outcome == "missing_content" else
                         "inner_json_parse" if parse_outcome == "model_json_invalid" else
                         "inner_model_error")
                return result(error_code=call.error_code or "MODEL_INVALID_JSON",
                              error_detail=call.error_detail or "질문별 제안을 파싱하지 못했습니다.",
                              stage=stage, question_index=index)
            components.append(call.parsed)
            selected_hits.append(matched)
        if time.perf_counter() - started > self.settings.model_timeout_seconds:
            return result(error_code="MODEL_TIMEOUT", error_detail="질문별 모델 전체 제한 초과",
                          stage="inner_timeout", question_index=len(questions) - 1)
        try:
            combined, drafts = compose_question_proposals(
                components, questions, selected_hits,
                quote_draft=self.settings.model_quote_draft)
        except CompositionError as exc:
            return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 제안을 안전하게 결합할 수 없습니다.",
                          stage=exc.stage, question_index=exc.question_index)
        except (ValueError, ValidationError, TypeError, KeyError):
            return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 제안을 안전하게 결합할 수 없습니다.",
                          stage="combined_schema")
        return result(parsed=combined, drafts=drafts)
