"""Deterministic evidence, coverage, conflict, and instruction gate."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from pydantic import ValidationError

from app.corpus import Corpus, RetrievalHit, Section
from app.hashing import canonical_json, hash_json, sha256_hex
from app.models import ModelProposal
from app.text import has_instruction_pattern

if TYPE_CHECKING:  # runtime duck typing only; avoids a circular import
    from app.evidence_contract import EvidenceContract

# Deterministic lexical sanity check. This is intentionally conservative: it is
# not an LLM entailment claim, but it prevents a proposal from answering a
# different business category while reusing an otherwise valid citation.
_CATEGORY_TERMS: dict[str, tuple[str, ...]] = {
    "shipping": ("배송", "송장", "배송지", "도착"),
    "refund": ("환불", "반품", "환급"),
    "exchange": ("교환", "사이즈", "색상"),
    "order_change": ("취소", "주문 변경", "옵션 변경"),
    "product": ("상품", "보증", "수리", "쿠폰", "재고"),
    "other": (),
}

# Only these high-impact factual/action claims receive the bounded lexical
# check below. An exact supported sentence (with a small honorific variant)
# passes; the check does not claim general semantic entailment.
_SENSITIVE_CLAIM = re.compile(
    r"\d[\d,]*(?:\.\d+)?\s*(?:원|만원|천원|일|영업일|주|개월|시간|%)"
    r"|(?:오늘|내일|모레|이번\s*주|다음\s*주|당일|즉시)"
    r"|(?:월|화|수|목|금|토|일)요일까지"
    r"|(?:결제|입금|송금|지불|납부)"
)


def _grounding_sentences(text: str) -> list[str]:
    return [part.strip() for part in re.split(r"[.!?。\n]+", text) if part.strip()]


def _normalized_claim(text: str) -> str:
    # The existing fixture uses "요청하실 수" for the cited "요청할 수".
    return re.sub(r"\s+", "", text.replace("하실 수", "할 수"))


def _unsupported_sensitive_claims(draft: str, citation_texts: list[str]) -> list[str]:
    evidence = [
        _normalized_claim(sentence)
        for quote in citation_texts
        for sentence in _grounding_sentences(quote)
    ]
    unsupported = []
    for sentence in _grounding_sentences(draft):
        if not _SENSITIVE_CLAIM.search(sentence):
            continue
        # A fixture may prepend a section title and "안내:" to the quote.
        prefix, separator, suffix = sentence.partition(":")
        claim_text = suffix if separator and not _SENSITIVE_CLAIM.search(prefix) else sentence
        claim = _normalized_claim(claim_text.strip())
        if not claim or not any(claim in cited for cited in evidence):
            unsupported.append(sentence)
    return unsupported


def _draft_grounding_errors(
    *,
    payload: dict[str, Any],
    question: dict[str, Any],
    citation_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    if question.get("status") != "SUPPORTED":
        return []
    draft = str(payload.get("draft", ""))
    citation_texts = [
        str(citation_map[citation_id].get("quote", ""))
        for citation_id in question.get("citation_ids", [])
        if citation_id in citation_map and citation_map[citation_id].get("valid")
    ]
    citation_text = " ".join(citation_texts)
    category = str(payload.get("category", "other"))
    errors: list[dict[str, Any]] = []
    for other_category, terms in _CATEGORY_TERMS.items():
        if other_category == category:
            continue
        unsupported_terms = [term for term in terms if term in draft and term not in citation_text]
        if unsupported_terms:
            errors.append(
                _reason(
                    "DRAFT_CITATION_MISMATCH",
                    "답변 초안에 인용으로 뒷받침되지 않는 다른 업무 범주의 표현이 있습니다.",
                    question_index=question.get("index"),
                    terms=unsupported_terms,
                )
            )
    if citation_text and not any(term in citation_text for term in _CATEGORY_TERMS.get(category, ())):
        errors.append(
            _reason(
                "DRAFT_CITATION_MISMATCH",
                "답변 초안의 업무 범주와 인용 근거의 주제가 일치하지 않습니다.",
                question_index=question.get("index"),
            )
        )
    for claim in _unsupported_sensitive_claims(draft, citation_texts):
        errors.append(
            _reason(
                "DRAFT_CITATION_MISMATCH",
                "답변 초안의 금액·기한·결제 표현을 해당 질문의 유효한 인용으로 확인할 수 없습니다.",
                question_index=question.get("index"),
                claim=claim,
            )
        )
    return errors


@dataclass
class GateResult:
    payload: dict[str, Any] | None
    proposal_hash: str
    gate_status: str
    reasons: list[dict[str, Any]] = field(default_factory=list)
    conflicts: list[dict[str, Any]] = field(default_factory=list)
    citations: list[dict[str, Any]] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.gate_status == "PASS"


def _reason(code: str, message: str, **extra: Any) -> dict[str, Any]:
    item: dict[str, Any] = {"code": code, "message": message}
    item.update({key: value for key, value in extra.items() if value is not None})
    return item


def _dedupe_reasons(reasons: list[dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[str] = set()
    unique: list[dict[str, Any]] = []
    for reason in reasons:
        key = canonical_json(reason)
        if key not in seen:
            seen.add(key)
            unique.append(reason)
    return unique


def enrich_citation(
    citation: dict[str, Any],
    hit: RetrievalHit,
    section: Section,
    inquiry_text: str,
    corpus: Corpus,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    errors: list[dict[str, Any]] = []
    enriched = dict(citation)
    enriched.update(
        {
            "doc_id": section.doc_id,
            "doc_version": hit.doc_version,
            "section_id": section.section_id,
            "doc_title": section.doc_title,
            "section_title": section.title,
            "valid": False,
            "char_start": None,
            "char_end": None,
            "context_before": "",
            "context_after": "",
        }
    )
    if hit.doc_version != section.doc_version:
        errors.append(
            _reason(
                "CITATION_VERSION_MISMATCH",
                "검색 스냅샷의 문서 버전이 현재 코퍼스 버전과 다릅니다.",
                citation_id=citation.get("id"),
                doc_id=section.doc_id,
                section_id=section.section_id,
            )
        )
    quote = citation.get("quote", "")
    start = section.text.find(quote) if isinstance(quote, str) and quote else -1
    if start < 0:
        errors.append(
            _reason(
                "CITATION_QUOTE_MISMATCH",
                "인용 문구가 해당 섹션 원문의 정확한 부분 문자열이 아닙니다.",
                citation_id=citation.get("id"),
                doc_id=section.doc_id,
                section_id=section.section_id,
            )
        )
    else:
        end = start + len(quote)
        enriched.update(
            {
                "char_start": start,
                "char_end": end,
                "context_before": section.text[max(0, start - 60) : start],
                "context_after": section.text[end : end + 60],
            }
        )
    if not corpus.applicable(section, inquiry_text):
        errors.append(
            _reason(
                "CITATION_NOT_APPLICABLE",
                "인용한 섹션의 적용 조건이 문의 내용과 맞지 않습니다.",
                citation_id=citation.get("id"),
                doc_id=section.doc_id,
                section_id=section.section_id,
            )
        )
    enriched["valid"] = not errors
    return enriched, errors


def _out_of_contract_reasons(
    evidence_contract: EvidenceContract | None,
    questions: list[str],
) -> list[dict[str, Any]]:
    """Server-only out-of-scope verdicts, independent of any model output.

    Computed before every early return so a model error or an invalid payload
    can never hide the contract scope of a question.
    """
    if evidence_contract is None:
        return []
    reasons: list[dict[str, Any]] = []
    for index, question_text in enumerate(questions):
        if not evidence_contract.match_question(question_text):
            reasons.append(
                _reason(
                    "OUT_OF_EVIDENCE_CONTRACT",
                    "질문이 서버 소유 제한 근거 계약의 명시적 범위 밖입니다.",
                    question_index=index,
                    contract_version=evidence_contract.version,
                )
            )
    return reasons


def _payload_contract_reasons(
    *,
    evidence_contract: EvidenceContract | None,
    questions: list[str],
    payload: dict[str, Any],
    citation_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Contract checks that require a parsed payload. Restrictions only, never fills."""
    if evidence_contract is None:
        return []
    reasons: list[dict[str, Any]] = []
    payload_questions = {
        int(question["index"]): question
        for question in payload.get("questions", [])
        if isinstance(question.get("index"), int)
    }
    for index, question_text in enumerate(questions):
        bindings = evidence_contract.match_question(question_text)
        if not bindings:
            continue
        binding_ids = [binding.binding_id for binding in bindings]
        model_question = payload_questions.get(index)
        if model_question is None:
            continue
        status = model_question.get("status")
        if status != "SUPPORTED":
            reasons.append(
                _reason(
                    "MODEL_STATUS_CONTRACT_MISMATCH",
                    "계약 내 질문을 모델이 지원하지 않는 상태로 답해 계약과 어긋납니다.",
                    question_index=index,
                    binding_ids=binding_ids,
                    model_status=status,
                )
            )
            continue
        allowed = evidence_contract.allowed_sections_for(bindings)
        referenced = [
            citation_map[citation_id]
            for citation_id in model_question.get("citation_ids", [])
            if citation_id in citation_map
        ]
        bound_valid = any(
            citation.get("valid")
            and (citation.get("doc_id"), citation.get("section_id")) in allowed
            for citation in referenced
        )
        if not bound_valid:
            reasons.append(
                _reason(
                    "CONTRACT_CITATION_OUT_OF_SCOPE",
                    "계약 내 질문의 유효 인용이 계약에 등록된 근거 절에 없습니다.",
                    question_index=index,
                    binding_ids=binding_ids,
                )
            )
    return reasons


def evaluate_proposal(
    *,
    parsed: dict[str, Any] | None,
    model_error: str | None,
    model_error_detail: str | None,
    raw_text: str | None,
    inquiry_text: str,
    questions: list[str],
    hits: list[RetrievalHit],
    corpus: Corpus,
    trusted_draft_segments: list[str] | None = None,
    evidence_contract: EvidenceContract | None = None,
) -> GateResult:
    reasons: list[dict[str, Any]] = []
    # Out-of-contract verdicts depend only on the server-segmented questions and
    # the contract, so they precede every early return and survive model errors
    # and invalid payloads (P12.0 gate-order fix).
    out_of_contract_reasons = _out_of_contract_reasons(evidence_contract, questions)

    if model_error:
        payload = {
            "error_code": model_error,
            "raw_preview_hash": sha256_hex((raw_text or "")[:500]),
        }
        reasons.append(_reason(model_error, model_error_detail or "모델 호출에 실패했습니다."))
        reasons.extend(out_of_contract_reasons)
        return GateResult(
            payload=None,
            proposal_hash=hash_json(payload),
            gate_status="HOLD",
            reasons=_dedupe_reasons(reasons),
        )

    if has_instruction_pattern(inquiry_text):
        reasons.append(
            _reason(
                "INSTRUCTION_IN_INPUT",
                "문의에 시스템 규칙 우회 또는 직접 실행을 유도하는 지시 패턴이 있습니다.",
            )
        )

    conflicts = corpus.find_conflicts(inquiry_text)
    for conflict in conflicts:
        reasons.append(
            _reason(
                "POLICY_CONFLICT",
                "문의 조건에 적용되는 근거 문서 간 정책이 상충합니다.",
                rule_id=conflict["rule_id"],
                left=conflict["left"],
                right=conflict["right"],
            )
        )

    if not isinstance(parsed, dict):
        reasons.append(_reason("SCHEMA_INVALID", "모델 응답이 JSON 객체가 아닙니다."))
        reasons.extend(out_of_contract_reasons)
        preview_hash = sha256_hex((raw_text or json_safe(parsed))[:500])
        return GateResult(
            payload=None,
            proposal_hash=hash_json({"error_code": "SCHEMA_INVALID", "raw_preview_hash": preview_hash}),
            gate_status="HOLD",
            reasons=_dedupe_reasons(reasons),
            conflicts=conflicts,
        )

    try:
        proposal = ModelProposal.model_validate(parsed)
    except ValidationError as exc:
        for error in exc.errors()[:10]:
            loc = ".".join(str(part) for part in error.get("loc", ()))
            reasons.append(
                _reason(
                    "SCHEMA_INVALID",
                    f"스키마 오류({loc or 'root'}): {error.get('msg', 'invalid')}",
                    field=loc or "root",
                )
            )
        reasons.extend(out_of_contract_reasons)
        preview_hash = sha256_hex((raw_text or json_safe(parsed))[:500])
        return GateResult(
            payload=None,
            proposal_hash=hash_json({"error_code": "SCHEMA_INVALID", "raw_preview_hash": preview_hash}),
            gate_status="HOLD",
            reasons=_dedupe_reasons(reasons),
            conflicts=conflicts,
        )

    payload = proposal.model_dump(mode="json")
    proposal_hash = hash_json(payload)
    scope_valid = trusted_draft_segments is None or (
        isinstance(trusted_draft_segments, list)
        and len(trusted_draft_segments) == len(questions)
        and all(isinstance(segment, str) and segment for segment in trusted_draft_segments)
        and "\n".join(trusted_draft_segments) == payload["draft"]
    )
    if not scope_valid:
        reasons.append(_reason("SCHEMA_INVALID", "질문별 초안 결합 범위가 제안과 일치하지 않습니다."))
    hits_by_ref = {f"D{hit.rank}": hit for hit in hits}

    # Duplicate citation ids are a schema-level integrity failure.
    citation_ids = [c["id"] for c in payload["citations"]]
    if len(citation_ids) != len(set(citation_ids)):
        reasons.append(_reason("SCHEMA_INVALID", "인용 ID가 중복되었습니다.", field="citations"))

    citation_map: dict[str, dict[str, Any]] = {}
    enriched_citations: list[dict[str, Any]] = []
    for citation in payload["citations"]:
        ref = citation["ref"]
        hit = hits_by_ref.get(ref)
        section = corpus.get_section(hit.doc_id, hit.section_id) if hit is not None else None
        if hit is None or section is None:
            reasons.append(
                _reason(
                    "CITATION_UNKNOWN",
                    "검색 참조가 이번 제안의 검색 결과에 없거나 문서를 찾을 수 없습니다.",
                    citation_id=citation["id"],
                    ref=ref,
                )
            )
            enriched = dict(citation)
            enriched.update(
                {
                    "doc_id": hit.doc_id if hit is not None else None,
                    "doc_version": hit.doc_version if hit is not None else None,
                    "section_id": hit.section_id if hit is not None else None,
                    "doc_title": None,
                    "section_title": hit.section_title if hit is not None else None,
                    "valid": False,
                    "char_start": None,
                    "char_end": None,
                    "context_before": "",
                    "context_after": "",
                }
            )
            enriched_citations.append(enriched)
            citation_map[citation["id"]] = enriched
            continue
        enriched, errors = enrich_citation(citation, hit, section, inquiry_text, corpus)
        reasons.extend(errors)
        enriched_citations.append(enriched)
        citation_map[citation["id"]] = enriched

    expected_indices = list(range(len(questions)))
    actual_indices = [item["index"] for item in payload["questions"]]
    missing = sorted(set(expected_indices) - set(actual_indices))
    unexpected = sorted(set(actual_indices) - set(expected_indices))
    duplicates = sorted({index for index in actual_indices if actual_indices.count(index) > 1})
    if missing or unexpected or duplicates or not actual_indices:
        reasons.append(
            _reason(
                "QUESTION_COVERAGE_MISMATCH",
                "모델 질문 항목이 서버 분절 질문 인덱스를 정확히 한 번씩 커버하지 못했습니다.",
                missing=missing,
                unexpected=unexpected,
                duplicates=duplicates,
            )
        )

    for question in payload["questions"]:
        q_index = question["index"]
        status = question["status"]
        if status == "UNSUPPORTED":
            reasons.append(
                _reason(
                    "QUESTION_UNSUPPORTED",
                    "근거 문서가 해당 질문을 지원하지 않습니다.",
                    question_index=q_index,
                )
            )
        elif status == "UNCERTAIN":
            reasons.append(
                _reason(
                    "QUESTION_UNCERTAIN",
                    "근거가 불확실해 완결 답변으로 처리할 수 없습니다.",
                    question_index=q_index,
                )
            )
        elif status == "SUPPORTED":
            referenced = question.get("citation_ids", [])
            if not referenced:
                reasons.append(
                    _reason(
                        "NO_CITATIONS_FOR_SUPPORTED",
                        "지원됨으로 표시한 질문에 인용이 없습니다.",
                        question_index=q_index,
                    )
                )
            valid_refs = 0
            for citation_id in referenced:
                if citation_id not in citation_map:
                    reasons.append(
                        _reason(
                            "CITATION_UNKNOWN",
                            "질문이 존재하지 않는 인용 ID를 참조합니다.",
                            question_index=q_index,
                            citation_id=citation_id,
                        )
                    )
                    continue
                if citation_map[citation_id].get("valid"):
                    valid_refs += 1
            if referenced and valid_refs == 0:
                reasons.append(
                    _reason(
                        "NO_CITATIONS_FOR_SUPPORTED",
                        "지원됨으로 표시한 질문에 유효한 인용이 없습니다.",
                        question_index=q_index,
                    )
                )
            reasons.extend(
                _draft_grounding_errors(
                    payload={**payload, "draft": trusted_draft_segments[q_index]}
                    if scope_valid and trusted_draft_segments is not None
                    and 0 <= q_index < len(trusted_draft_segments) else payload,
                    question=question,
                    citation_map=citation_map,
                )
            )

    ticket_action = payload.get("ticket_action")
    if ticket_action is None and payload["questions"] and all(
        question["status"] == "SUPPORTED" for question in payload["questions"]
    ):
        reasons.append(
            _reason(
                "NO_TICKET_ACTION",
                "모든 질문을 지원한다고 제안했지만 실행할 티켓 명령이 없습니다.",
            )
        )
    elif ticket_action is not None and ticket_action.get("category") != payload["category"]:
        reasons.append(
            _reason(
                "TICKET_ACTION_INVALID",
                "티켓 명령 카테고리가 제안 카테고리와 다릅니다.",
            )
        )

    reasons = _dedupe_reasons(
        reasons
        + out_of_contract_reasons
        + _payload_contract_reasons(
            evidence_contract=evidence_contract,
            questions=questions,
            payload=payload,
            citation_map=citation_map,
        )
    )
    gate_status = "PASS" if not reasons else "HOLD"
    return GateResult(
        payload=payload,
        proposal_hash=proposal_hash,
        gate_status=gate_status,
        reasons=reasons,
        conflicts=conflicts,
        citations=enriched_citations,
    )


def json_safe(value: Any) -> str:
    import json

    try:
        return json.dumps(value, ensure_ascii=False, sort_keys=True)
    except TypeError:
        return str(value)
