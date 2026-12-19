"""Versioned synthetic FAQ/policy corpus with deterministic retrieval and conflicts."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from app.hashing import canonical_json, sha256_hex
from app.text import bigrams, compact_text, normalize_text


class CorpusError(ValueError):
    pass


@dataclass(frozen=True)
class Section:
    doc_id: str
    doc_title: str
    doc_version: str
    document_category: str
    section_id: str
    title: str
    text: str
    applies_when_any: tuple[str, ...]
    keywords: tuple[str, ...]
    author: str
    license: str
    synthetic: bool
    effective_date: str

    @property
    def ref(self) -> tuple[str, str]:
        return (self.doc_id, self.section_id)

    def public_ref(self) -> dict[str, Any]:
        return {
            "doc_id": self.doc_id,
            "doc_title": self.doc_title,
            "doc_version": self.doc_version,
            "section_id": self.section_id,
            "title": self.title,
            "text": self.text,
            "category": self.document_category,
        }


@dataclass(frozen=True)
class RetrievalHit:
    rank: int
    score: float
    doc_id: str
    doc_version: str
    section_id: str
    section_title: str
    quote: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rank": self.rank,
            "score": round(self.score, 6),
            "doc_id": self.doc_id,
            "doc_version": self.doc_version,
            "section_id": self.section_id,
            "section_title": self.section_title,
            "quote": self.quote,
        }


@dataclass(frozen=True)
class ConflictRule:
    rule_id: str
    left: tuple[str, str]
    right: tuple[str, str]
    when_any: tuple[str, ...]
    description: str = ""
    unless_any: tuple[str, ...] = ()


class Corpus:
    def __init__(
        self,
        *,
        version: str,
        fingerprint: str,
        sections: dict[tuple[str, str], Section],
        documents: dict[str, dict[str, Any]],
        conflicts: list[ConflictRule],
    ) -> None:
        self.version = version
        self.fingerprint = fingerprint
        self.sections = sections
        self.documents = documents
        self.conflicts = conflicts

    @property
    def section_list(self) -> list[Section]:
        return [self.sections[key] for key in sorted(self.sections)]

    def get_section(self, doc_id: str, section_id: str) -> Section | None:
        return self.sections.get((doc_id, section_id))

    def search(self, query: str, top_k: int = 5) -> list[RetrievalHit]:
        norm_query = normalize_text(query)
        compact_query = compact_text(query)
        query_bigrams = bigrams(query)
        query_tokens = {
            token for token in normalize_text(query).replace("?", " ").replace(".", " ").split()
            if len(token) >= 2
        }
        scored: list[tuple[float, Section]] = []
        for section in self.section_list:
            haystack = normalize_text(
                " ".join([section.doc_title, section.title, section.text, " ".join(section.keywords)])
            )
            compact_haystack = compact_text(haystack)
            keyword_hits = sum(
                1
                for keyword in section.keywords
                if normalize_text(keyword) in norm_query or compact_text(keyword) in compact_query
            )
            token_hits = sum(1 for token in query_tokens if token in haystack)
            section_bigrams = bigrams(haystack)
            overlap = len(query_bigrams & section_bigrams)
            bigram_score = overlap / max(1, len(query_bigrams))
            score = (keyword_hits * 4.0) + (token_hits * 1.5) + (bigram_score * 6.0)
            if compact_query and compact_query in compact_haystack:
                score += 2.0
            if score > 0.0:
                scored.append((score, section))
        scored.sort(key=lambda item: (-item[0], item[1].doc_id, item[1].section_id))
        hits: list[RetrievalHit] = []
        for rank, (score, section) in enumerate(scored[:top_k], start=1):
            hits.append(
                RetrievalHit(
                    rank=rank,
                    score=score,
                    doc_id=section.doc_id,
                    doc_version=section.doc_version,
                    section_id=section.section_id,
                    section_title=f"{section.doc_title} / {section.title}",
                    quote=section.text,
                )
            )
        return hits

    def applicable(self, section: Section, inquiry_text: str) -> bool:
        if not section.applies_when_any:
            return True
        norm_inquiry = normalize_text(inquiry_text)
        compact_inquiry = compact_text(inquiry_text)
        return any(
            normalize_text(term) in norm_inquiry or compact_text(term) in compact_inquiry
            for term in section.applies_when_any
        )

    def find_conflicts(self, inquiry_text: str) -> list[dict[str, Any]]:
        norm_inquiry = normalize_text(inquiry_text)
        compact_inquiry = compact_text(inquiry_text)
        found: list[dict[str, Any]] = []
        for rule in self.conflicts:
            triggered = any(
                normalize_text(term) in norm_inquiry or compact_text(term) in compact_inquiry
                for term in rule.when_any
            )
            if not triggered:
                continue
            if any(
                normalize_text(term) in norm_inquiry or compact_text(term) in compact_inquiry
                for term in rule.unless_any
            ):
                continue
            left = self.sections.get(rule.left)
            right = self.sections.get(rule.right)
            if left is None or right is None:
                raise CorpusError(f"conflict rule {rule.rule_id} references unknown section")
            found.append(
                {
                    "rule_id": rule.rule_id,
                    "description": rule.description,
                    "left": left.public_ref(),
                    "right": right.public_ref(),
                }
            )
        return found

    def snapshot(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "fingerprint": self.fingerprint,
            "document_count": len(self.documents),
            "section_count": len(self.sections),
            "conflict_rule_count": len(self.conflicts),
        }


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_corpus(corpus_dir: Path | str) -> Corpus:
    root = Path(corpus_dir)
    if not root.is_dir():
        raise CorpusError(f"corpus directory not found: {root}")
    manifest_path = root / "manifest.json"
    if not manifest_path.is_file():
        raise CorpusError("corpus manifest.json is missing")
    manifest = _read_json(manifest_path)
    version = manifest.get("version")
    if not isinstance(version, str) or not version.strip():
        raise CorpusError("corpus manifest version is required")

    documents: dict[str, dict[str, Any]] = {}
    sections: dict[tuple[str, str], Section] = {}
    fingerprint_payload: list[dict[str, Any]] = []
    for path in sorted(root.glob("*.json")):
        if path.name in {"manifest.json", "conflicts.json"}:
            continue
        doc = _read_json(path)
        doc_id = doc.get("doc_id")
        doc_version = doc.get("version")
        if not isinstance(doc_id, str) or not doc_id:
            raise CorpusError(f"{path.name}: doc_id is required")
        if doc_id in documents:
            raise CorpusError(f"duplicate doc_id: {doc_id}")
        if not isinstance(doc_version, str) or not doc_version:
            raise CorpusError(f"{doc_id}: version is required")
        raw_sections = doc.get("sections")
        if not isinstance(raw_sections, list) or not raw_sections:
            raise CorpusError(f"{doc_id}: sections are required")
        if doc.get("synthetic") is not True:
            raise CorpusError(f"{doc_id}: synthetic must be true")
        documents[doc_id] = doc
        for raw_section in raw_sections:
            section_id = raw_section.get("section_id")
            text = raw_section.get("text")
            if not isinstance(section_id, str) or not section_id:
                raise CorpusError(f"{doc_id}: section_id is required")
            if not isinstance(text, str) or len(text.strip()) < 5:
                raise CorpusError(f"{doc_id}/{section_id}: text is required")
            section = Section(
                doc_id=doc_id,
                doc_title=str(doc.get("title", doc_id)),
                doc_version=doc_version,
                document_category=str(doc.get("category", "other")),
                section_id=section_id,
                title=str(raw_section.get("title", section_id)),
                text=text,
                applies_when_any=tuple(raw_section.get("applies_when_any", []) or []),
                keywords=tuple(raw_section.get("keywords", []) or []),
                author=str(doc.get("author", "")),
                license=str(doc.get("license", "")),
                synthetic=True,
                effective_date=str(doc.get("effective_date", "")),
            )
            if section.ref in sections:
                raise CorpusError(f"duplicate section: {doc_id}/{section_id}")
            sections[section.ref] = section
        fingerprint_payload.append(
            {
                # Include all source metadata, not only answer text. Approval
                # bindings must change when applicability or provenance changes.
                "document": doc,
            }
        )

    conflicts: list[ConflictRule] = []
    conflicts_path = root / "conflicts.json"
    if conflicts_path.is_file():
        raw_conflicts = _read_json(conflicts_path)
        for raw in raw_conflicts.get("rules", []):
            rule = ConflictRule(
                rule_id=str(raw["rule_id"]),
                left=(str(raw["left"]["doc_id"]), str(raw["left"]["section_id"])),
                right=(str(raw["right"]["doc_id"]), str(raw["right"]["section_id"])),
                when_any=tuple(raw.get("when_any", []) or []),
                unless_any=tuple(raw.get("unless_any", []) or []),
                description=str(raw.get("description", "")),
            )
            if rule.left not in sections or rule.right not in sections:
                raise CorpusError(f"conflict rule {rule.rule_id} references unknown section")
            if not rule.when_any:
                raise CorpusError(f"conflict rule {rule.rule_id} requires when_any")
            conflicts.append(rule)

    fingerprint = sha256_hex(
        canonical_json(
            {
                "documents": sorted(
                    fingerprint_payload,
                    key=lambda item: item["document"].get("doc_id", ""),
                ),
                "conflicts": [
                    {
                        "rule_id": rule.rule_id,
                        "left": list(rule.left),
                        "right": list(rule.right),
                        "when_any": list(rule.when_any),
                        "unless_any": list(rule.unless_any),
                    }
                    for rule in conflicts
                ],
            }
        )
    )
    return Corpus(
        version=version,
        fingerprint=fingerprint,
        sections=sections,
        documents=documents,
        conflicts=conflicts,
    )
