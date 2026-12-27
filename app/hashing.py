"""Canonical JSON hashing and approval binding."""

from __future__ import annotations

import hashlib
import json
from typing import Any


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def sha256_hex(data: str | bytes) -> str:
    raw = data.encode("utf-8") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


def hash_json(obj: Any) -> str:
    return sha256_hex(canonical_json(obj))


def cited_document_versions(citations: list[dict[str, Any]] | None) -> list[dict[str, str]]:
    seen: dict[tuple[str, str], dict[str, str]] = {}
    for citation in citations or []:
        if not isinstance(citation, dict):
            continue
        doc_id = citation.get("doc_id")
        doc_version = citation.get("doc_version")
        if isinstance(doc_id, str) and isinstance(doc_version, str):
            seen[(doc_id, doc_version)] = {"doc_id": doc_id, "version": doc_version}
    return [seen[key] for key in sorted(seen)]


def tool_args_hash(ticket_action: dict[str, Any] | None) -> str:
    return hash_json(ticket_action)


def effective_ticket_args(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    if not isinstance(payload, dict):
        return None
    action = payload.get("ticket_action")
    if not isinstance(action, dict):
        return None
    return {
        "command": action.get("command"),
        "category": action.get("category"),
        "summary": action.get("summary"),
        "draft": payload.get("draft"),
    }


def approval_binding(
    *,
    inquiry_id: str,
    proposal_hash: str,
    doc_versions: list[dict[str, str]],
    corpus_fingerprint: str,
    tool_hash: str,
    reviewer_id: str,
    evidence_contract_fingerprint: str | None = None,
) -> dict[str, Any]:
    fields = {
        "inquiry_id": inquiry_id,
        "proposal_hash": proposal_hash,
        "cited_document_versions": sorted(doc_versions, key=lambda d: (d["doc_id"], d["version"])),
        "corpus_fingerprint": corpus_fingerprint,
        "tool_args_hash": tool_hash,
        "reviewer_id": reviewer_id,
    }
    if evidence_contract_fingerprint is not None:
        # Included only while the restricted evidence contract is enabled, so
        # the flag-off binding stays byte-identical to the original contract.
        fields["evidence_contract_fingerprint"] = evidence_contract_fingerprint
    return {"fields": fields, "bound_hash": hash_json(fields)}
