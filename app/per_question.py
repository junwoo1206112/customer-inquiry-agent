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
from app.providers import (  # noqa: F401
    COMPONENT_REPAIR_PROMPTS,
    CompositionComponentFact,
    CompositionDiagnostic,
    ModelCallResult,
    OllamaProvider,
)


class CompositionError(ValueError):
    """Fixed failure stage; exception text is never included in diagnostic metadata."""

    def __init__(self, stage: str, message: str, question_index: int | None = None) -> None:
        super().__init__(message)
        self.stage = stage
        self.question_index = question_index


def _retry_candidate(components: list[dict[str, Any]], questions: list[str],
                     hits: list[RetrievalHit]) -> int | None:
    """Return the sole isolated action omission, after structural/evidence checks."""
    missing: list[int] = []
    categories: set[str] = set()
    if len(components) != len(questions) or len(hits) != len(questions):
        return None
    for index, (raw, question, hit) in enumerate(zip(components, questions, hits, strict=True)):
        try:
            item = ModelProposal.model_validate(raw)
        except (ValidationError, ValueError, TypeError):
            return None
        if (len(item.questions) != 1 or item.questions[0].index != 0
                or item.questions[0].text != question or item.questions[0].status != "SUPPORTED"):
            return None
        categories.add(item.category)
        if len(categories) != 1:
            return None
        by_id = {citation.id: citation for citation in item.citations}
        selected = item.questions[0].citation_ids
        if (not selected or len(selected) != len(set(selected))
                or len(by_id) != len(item.citations) or any(cid not in by_id for cid in selected)
                or any(citation.ref != "D1" or citation.quote not in hit.quote
                       for citation in item.citations)):
            return None
        if item.ticket_action is None:
            missing.append(index)
        elif item.ticket_action.category != item.category:
            return None
    return missing[0] if len(missing) == 1 else None


def component_facts(components: list[dict[str, Any]], hits: list[RetrievalHit],
                    corpus: Corpus, *, include_full_hit: bool = False,
                    questions: list[str] | None = None) -> tuple[CompositionComponentFact, ...]:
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
        selected = proposal.questions[0].citation_ids if len(proposal.questions) == 1 else []
        citations = {citation.id: citation for citation in proposal.citations}
        full_hit = "unknown"
        if include_full_hit:
            full_hit = "yes" if (section is not None and selected and len(selected) == len(set(selected))
                                 and len(citations) == len(proposal.citations)
                                 and set(selected) == set(citations)
                                 and all(cid in citations and citations[cid].ref == "D1"
                                         and citations[cid].quote == hits[index].quote == section.text
                                         for cid in selected)) else "no"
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
            emitted_citation="yes" if proposal.citations else "no",
            selected_full_hit=full_hit,
            question_text_matches=("yes" if (questions is not None and index < len(questions)
                                            and len(proposal.questions) == 1
                                            and proposal.questions[0].text == questions[index]) else "no")
            if include_full_hit else "unknown",
        ))
    return tuple(facts)


def compose_question_proposals(
    components: list[dict[str, Any]], questions: list[str], hits: list[RetrievalHit],
    *, quote_draft: bool = False, unsupported_category_hold: bool = False,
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
    supported_category: str | None = None
    validated_components: list[ModelProposal] = []
    for index, (raw, question, hit) in enumerate(zip(components, questions, hits, strict=True)):
        try:
            proposal = ModelProposal.model_validate(raw)
        except ValidationError as exc:
            raise CompositionError("component_schema", "invalid question component", index) from exc
        if (len(proposal.questions) != 1 or proposal.questions[0].index != 0
                or proposal.questions[0].text != question):
            raise CompositionError("question_coverage", "single question coverage mismatch", index)
        item = proposal.questions[0]
        validated_components.append(proposal)
        categories.add(proposal.category)
        if not unsupported_category_hold and len(categories) != 1:
            raise CompositionError("category_mismatch", "question categories differ", index)
        if item.status == "SUPPORTED":
            if supported_category is not None and proposal.category != supported_category:
                raise CompositionError("category_mismatch", "supported question categories differ", index)
            supported_category = proposal.category
        if any(citation.ref != "D1" for citation in proposal.citations):
            raise CompositionError("citation_contract", "subproposal cited an unknown hit", index)
        rename = {citation.id: f"q{index + 1}_{citation.id}" for citation in proposal.citations}
        if len(rename) != len(proposal.citations):
            raise CompositionError("citation_contract", "duplicate subproposal citation IDs", index)
        citations.extend({"id": rename[citation.id], "ref": f"D{hit.rank}",
                          "quote": citation.quote} for citation in proposal.citations)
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
    if unsupported_category_hold and len(categories) != 1:
        if supported_category is None:
            raise CompositionError("category_mismatch", "unsupported question categories differ")
        for index, proposal in enumerate(validated_components):
            if proposal.category == supported_category:
                continue
            item = proposal.questions[0]
            if item.status != "UNSUPPORTED":
                raise CompositionError("category_mismatch", "question categories differ", index)
            if item.citation_ids or proposal.citations or proposal.ticket_action is not None:
                raise CompositionError("citation_contract", "unsupported component carries evidence or action", index)
    summary = " / ".join(summaries)
    if all_supported and len(summary) > 120:
        raise CompositionError("composition_limits", "combined action summary too long")
    category = supported_category or components[0]["category"]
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
            "+quote-draft-v1" if self.settings.model_quote_draft else "") + (
            "+per-question-action-retry-v1" if self.settings.model_per_question_action_retry else "") + (
            "+component-repair-v1" if self.settings.model_component_repair else "")
        if self.settings.model_supported_status_guidance:
            prompt_version += "+supported-status-v1"
        if self.settings.model_unsupported_category_hold:
            prompt_version += "+unsupported-category-hold-v1"
        digests: list[str] = []
        components: list[dict[str, Any]] = []
        selected_hits: list[RetrievalHit] = []
        retry_outcome = ("not_needed" if (self.settings.model_per_question_action_retry
                                          or self.settings.model_component_repair) else None)
        retry_index: int | None = None

        def repair_component(question: str, hit: RetrievalHit, stage: str,
                             expected_category: str | None = None) -> dict[str, Any] | str:
            """One bounded repair call; returns a parsed component or a fixed failure outcome."""
            remaining = self.settings.model_timeout_seconds - (time.perf_counter() - started)
            if remaining < 0.1:
                return "budget_exhausted"
            hint = COMPONENT_REPAIR_PROMPTS[stage]
            if expected_category is not None:
                hint = hint.format(category=expected_category)
            limit = min(remaining, self.settings.model_retry_timeout_seconds, 15.0)
            inner = OllamaProvider(replace(self.settings, model_timeout_seconds=limit,
                                           model_retry_timeout_seconds=limit,
                                           model_structured_output=True))
            call = inner.propose(inquiry_id=inquiry_id, inquiry_text=question,
                                 questions=[question], hits=[replace(hit, rank=1)],
                                 corpus=corpus, _repair_hint=hint)
            digests.append(call.model_digest)
            if call.error_code or call.parsed is None:
                return "repair_error"
            if time.perf_counter() - started > self.settings.model_timeout_seconds:
                return "budget_exhausted"
            if any(digest in ("unverified", "not-installed") for digest in digests) or len(set(digests)) != 1:
                return "digest_mismatch"
            return call.parsed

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
                    stage, question_index, component_facts(
                        components, selected_hits, corpus,
                        include_full_hit=self.settings.model_component_full_quote_diagnostics,
                        questions=questions),
                    retry_outcome, retry_index,
                    self.settings.model_component_citation_diagnostics,
                    self.settings.model_component_full_quote_diagnostics)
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
                if self.settings.model_component_repair and call.error_code == "MODEL_INVALID_JSON":
                    retry_index = index
                    repaired = repair_component(question, matched, "inner")
                    if isinstance(repaired, dict):
                        components.append(repaired)
                        selected_hits.append(matched)
                        retry_outcome = "repair_accepted"
                        continue
                    retry_outcome = repaired
                return result(error_code=call.error_code or "MODEL_INVALID_JSON",
                              error_detail=call.error_detail or "질문별 제안을 파싱하지 못했습니다.",
                              stage=stage, question_index=index)
            components.append(call.parsed)
            selected_hits.append(matched)
        if self.settings.model_per_question_action_retry:
            target = _retry_candidate(components, questions, selected_hits)
            if target is not None:
                retry_index = target
                remaining = self.settings.model_timeout_seconds - (time.perf_counter() - started)
                if remaining < 0.1:
                    retry_outcome = "budget_exhausted"
                    return result(error_code="MODEL_TIMEOUT", error_detail="질문별 모델 전체 제한 초과",
                                  stage="inner_timeout", question_index=target)
                limit = min(remaining, self.settings.model_retry_timeout_seconds, 15.0)
                inner = OllamaProvider(replace(self.settings, model_timeout_seconds=limit,
                                               model_retry_timeout_seconds=limit,
                                               model_structured_output=True))
                retry = inner.propose(inquiry_id=inquiry_id, inquiry_text=questions[target],
                                      questions=[questions[target]],
                                      hits=[replace(selected_hits[target], rank=1)],
                                      corpus=corpus, _retry=True)
                digests.append(retry.model_digest)
                if retry.error_code or retry.parsed is None:
                    retry_outcome = "retry_error"
                    return result(error_code=retry.error_code or "MODEL_INVALID_JSON",
                                  error_detail="질문별 재제안 실패",
                                  stage="inner_timeout" if retry.error_code == "MODEL_TIMEOUT" else "inner_model_error",
                                  question_index=target)
                if (time.perf_counter() - started > self.settings.model_timeout_seconds):
                    retry_outcome = "budget_exhausted"
                    return result(error_code="MODEL_TIMEOUT", error_detail="질문별 모델 전체 제한 초과",
                                  stage="inner_timeout", question_index=target)
                if any(digest in ("unverified", "not-installed") for digest in digests) or len(set(digests)) != 1:
                    retry_outcome = "digest_mismatch"
                    return result(error_code="MODEL_INVALID_JSON", error_detail="모델 버전이 일치하지 않습니다.",
                                  stage="inner_model_error", question_index=target)
                replacement = components.copy()
                replacement[target] = retry.parsed
                if (_retry_candidate(replacement, questions, selected_hits) is not None
                        or not _valid_retry_replacement(components[target], retry.parsed,
                                                        questions[target], selected_hits[target])):
                    retry_outcome = "invalid_retry"
                    return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 재제안 검증 실패",
                                  stage="action_contract", question_index=target)
                components = replacement
                retry_outcome = "accepted"
            elif any(fact.action_state == "absent" and fact.status == "SUPPORTED"
                     for fact in component_facts(components, selected_hits, corpus)):
                retry_outcome = "ineligible"
        if time.perf_counter() - started > self.settings.model_timeout_seconds:
            return result(error_code="MODEL_TIMEOUT", error_detail="질문별 모델 전체 제한 초과",
                          stage="inner_timeout", question_index=len(questions) - 1)
        try:
            combined, drafts = compose_question_proposals(
                components, questions, selected_hits,
                quote_draft=self.settings.model_quote_draft,
                unsupported_category_hold=self.settings.model_unsupported_category_hold)
        except CompositionError as exc:
            if (self.settings.model_component_repair and exc.question_index is not None
                    and exc.stage in COMPONENT_REPAIR_PROMPTS):
                repair_index = exc.question_index
                retry_index = repair_index
                expected_category = None
                if exc.stage == "category_mismatch":
                    source = 1 if repair_index == 0 and len(components) > 1 else 0
                    try:
                        expected_category = ModelProposal.model_validate(components[source]).category
                    except (ValidationError, ValueError, TypeError):
                        expected_category = None
                repaired = repair_component(questions[repair_index], selected_hits[repair_index],
                                            exc.stage, expected_category)
                if isinstance(repaired, str):
                    retry_outcome = repaired
                    return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 제안을 안전하게 결합할 수 없습니다.",
                                  stage=exc.stage, question_index=repair_index)
                replacement = components.copy()
                replacement[repair_index] = repaired
                try:
                    combined, drafts = compose_question_proposals(
                        replacement, questions, selected_hits,
                        quote_draft=self.settings.model_quote_draft,
                        unsupported_category_hold=self.settings.model_unsupported_category_hold)
                except CompositionError as second:
                    retry_outcome = "repair_invalid"
                    return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 제안을 안전하게 결합할 수 없습니다.",
                                  stage=second.stage, question_index=second.question_index)
                components = replacement
                retry_outcome = "repair_accepted"
            else:
                return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 제안을 안전하게 결합할 수 없습니다.",
                              stage=exc.stage, question_index=exc.question_index)
        except (ValueError, ValidationError, TypeError, KeyError):
            return result(error_code="MODEL_INVALID_JSON", error_detail="질문별 제안을 안전하게 결합할 수 없습니다.",
                          stage="combined_schema")
        return result(parsed=combined, drafts=drafts)


def _valid_retry_replacement(original: dict[str, Any], replacement: dict[str, Any],
                             question: str, hit: RetrievalHit) -> bool:
    try:
        old = ModelProposal.model_validate(original)
        new = ModelProposal.model_validate(replacement)
    except (ValidationError, ValueError, TypeError):
        return False
    if (new.category != old.category or len(new.questions) != 1
            or new.questions[0].index != 0 or new.questions[0].text != question
            or new.questions[0].status != "SUPPORTED" or new.ticket_action is None
            or new.ticket_action.category != new.category):
        return False
    by_id = {citation.id: citation for citation in new.citations}
    selected = new.questions[0].citation_ids
    return (bool(selected) and len(selected) == len(set(selected))
            and len(by_id) == len(new.citations)
            and all(cid in by_id for cid in selected)
            and all(citation.ref == "D1" and citation.quote in hit.quote
                    for citation in new.citations))
