"""Server-owned restricted evidence contract for the synthetic demo scope.

The contract is a draft, human-review-pending artifact derived only from the
existing synthetic corpus metadata. It never derives scope from model output,
retrieval scores, or citation string matching, and the gate only *adds* hold
reasons with it; the server never fills proposal fields from it.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.corpus import Corpus
from app.gate import _grounding_sentences
from app.hashing import canonical_json, sha256_hex
from app.models import ALLOWED_CATEGORIES
from app.text import compact_text, normalize_text

DRAFT_POLICY_STATUS = "draft-pending-human-approval"
OWNER_APPROVED_POLICY_STATUS = "owner-approved-2026-12-27"
ALLOWED_POLICY_STATUSES = (DRAFT_POLICY_STATUS, OWNER_APPROVED_POLICY_STATUS)


class EvidenceContractError(ValueError):
    """Fixed contract validation failure; message text is static."""


@dataclass(frozen=True)
class ContractBinding:
    binding_id: str
    category: str
    trigger_any: tuple[str, ...]
    applies_when_any: tuple[str, ...]
    answer_sections: tuple[tuple[str, str], ...]
    answer_sentences: tuple[str, ...]

    @property
    def allowed_sections(self) -> frozenset[tuple[str, str]]:
        return frozenset(self.answer_sections)


class EvidenceContract:
    def __init__(
        self,
        *,
        version: str,
        corpus_version: str,
        policy_status: str,
        fingerprint: str,
        bindings: tuple[ContractBinding, ...],
    ) -> None:
        self.version = version
        self.corpus_version = corpus_version
        self.policy_status = policy_status
        self.fingerprint = fingerprint
        self.bindings = bindings

    def _matches(self, terms: tuple[str, ...], question: str) -> bool:
        norm_question = normalize_text(question)
        compact_question = compact_text(question)
        return any(
            normalize_text(term) in norm_question or compact_text(term) in compact_question
            for term in terms
        )

    def match_question(self, question: str) -> list[ContractBinding]:
        """Deterministic in-scope bindings for one server-segmented question.

        A binding matches only when a trigger term AND an application condition
        both appear in the question segment. Empty applies_when_any imposes no
        extra condition. The result is sorted by binding id, so it never
        depends on file order.
        """
        matched = [
            binding
            for binding in self.bindings
            if self._matches(binding.trigger_any, question)
            and (not binding.applies_when_any or self._matches(binding.applies_when_any, question))
        ]
        return sorted(matched, key=lambda binding: binding.binding_id)

    def allowed_sections_for(self, bindings: list[ContractBinding]) -> frozenset[tuple[str, str]]:
        return frozenset().union(*(binding.allowed_sections for binding in bindings)) if bindings else frozenset()

    def snapshot(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "corpus_version": self.corpus_version,
            "policy_status": self.policy_status,
            "fingerprint": self.fingerprint,
            "binding_count": len(self.bindings),
        }


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise EvidenceContractError(message)


def _terminal_stripped(sentence: str) -> str:
    return sentence.strip().rstrip(".!?。")


def load_evidence_contract(path: Path | str, corpus: Corpus) -> EvidenceContract:
    """Load and fully validate the draft contract against the loaded corpus."""
    root = Path(path)
    if not root.is_file():
        raise EvidenceContractError(f"evidence contract file not found: {root}")
    raw = _read_json(root)
    _require(isinstance(raw, dict), "evidence contract must be a JSON object")
    version = raw.get("version")
    corpus_version = raw.get("corpus_version")
    policy_status = raw.get("policy_status")
    _require(isinstance(version, str) and version.strip(), "evidence contract version is required")
    _require(
        isinstance(corpus_version, str) and corpus_version == corpus.version,
        "evidence contract corpus_version must match the loaded corpus",
    )
    _require(raw.get("synthetic") is True, "evidence contract must be synthetic")
    _require(
        policy_status in ALLOWED_POLICY_STATUSES,
        "evidence contract policy_status must be draft-pending-human-approval or owner-approved-2026-12-27",
    )
    raw_bindings = raw.get("bindings")
    _require(isinstance(raw_bindings, list) and raw_bindings, "evidence contract requires bindings")

    bindings: list[ContractBinding] = []
    seen_ids: set[str] = set()
    for raw_binding in raw_bindings:
        _require(isinstance(raw_binding, dict), "binding must be an object")
        binding_id = raw_binding.get("binding_id")
        _require(isinstance(binding_id, str) and binding_id, "binding_id is required")
        _require(binding_id not in seen_ids, f"duplicate binding id: {binding_id}")
        seen_ids.add(binding_id)
        category = raw_binding.get("category")
        _require(category in ALLOWED_CATEGORIES, f"{binding_id}: invalid category")
        trigger = raw_binding.get("trigger_any")
        _require(
            isinstance(trigger, list) and bool(trigger)
            and all(isinstance(term, str) and term for term in trigger),
            f"{binding_id}: trigger_any is required",
        )
        applies = raw_binding.get("applies_when_any", [])
        _require(
            isinstance(applies, list) and all(isinstance(term, str) and term for term in applies),
            f"{binding_id}: applies_when_any must be a list of terms",
        )
        raw_sections = raw_binding.get("answer_sections")
        _require(
            isinstance(raw_sections, list) and raw_sections,
            f"{binding_id}: answer_sections are required",
        )
        sections: list[tuple[str, str]] = []
        section_texts: list[str] = []
        for entry in raw_sections:
            _require(isinstance(entry, dict), f"{binding_id}: answer section must be an object")
            doc_id = entry.get("doc_id")
            section_id = entry.get("section_id")
            _require(isinstance(doc_id, str) and isinstance(section_id, str), f"{binding_id}: section refs required")
            section = corpus.get_section(doc_id, section_id)
            _require(section is not None, f"{binding_id}: unknown section {doc_id}/{section_id}")
            _require(
                section.document_category == category,
                f"{binding_id}: category must match the bound section's document category",
            )
            sections.append((doc_id, section_id))
            section_texts.append(section.text)
        raw_sentences = raw_binding.get("answer_sentences")
        _require(
            isinstance(raw_sentences, list) and raw_sentences,
            f"{binding_id}: answer_sentences are required",
        )
        grounding = {
            _terminal_stripped(sentence)
            for text in section_texts
            for sentence in _grounding_sentences(text)
        }
        for sentence in raw_sentences:
            _require(
                isinstance(sentence, str) and _terminal_stripped(sentence) in grounding,
                f"{binding_id}: answer sentence is not an exact sentence of a bound section",
            )
        bindings.append(
            ContractBinding(
                binding_id=binding_id,
                category=str(category),
                trigger_any=tuple(trigger),
                applies_when_any=tuple(applies),
                answer_sections=tuple(sections),
                answer_sentences=tuple(raw_sentences),
            )
        )

    fingerprint = sha256_hex(canonical_json(raw))
    return EvidenceContract(
        version=version,
        corpus_version=corpus_version,
        policy_status=str(policy_status),
        fingerprint=fingerprint,
        bindings=tuple(bindings),
    )
