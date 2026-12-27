"""Workflow service: intake, proposal gate, review binding, sandbox execution."""

from __future__ import annotations

import json
import re
import uuid
from typing import Any

from app.config import Settings
from app.corpus import Corpus, load_corpus
from app.db import Database, append_event, json_loads_or, row_to_dict, utc_now
from app.errors import AppError
from app.evidence_contract import EvidenceContract, EvidenceContractError, load_evidence_contract
from app.gate import evaluate_proposal
from app.hashing import (
    approval_binding,
    cited_document_versions,
    effective_ticket_args,
    hash_json,
    tool_args_hash,
)
from app.providers import (
    CompositionDiagnostic,
    ModelCallResult,
    ModelHttpBoundaryDiagnostic,
    ModelPhaseDiagnostic,
    ModelProvider,
    build_provider,
)
from app.retrieval import select_retrieval_hits
from app.safe_http import SafeHttpError, base_port, validate_loopback_url
from app.sandbox_client import SandboxCallResult, SandboxClient
from app.text import has_pii_pattern, split_questions

IDEMPOTENCY_KEY_PATTERN = re.compile(r"^[A-Za-z0-9._:-]{4,128}$")


def ticket_identity_errors(
    primary: SandboxCallResult,
    fetched: SandboxCallResult,
    expected: dict[str, Any] | None,
) -> list[str]:
    """Check both sandbox responses against the approved, server-built ticket arguments."""
    if expected is None or not primary.ticket_id:
        return ["EXPECTED_TICKET_MISSING"]
    errors: list[str] = []
    for label, result in (("primary", primary), ("get", fetched)):
        body = result.body
        if not isinstance(body, dict):
            errors.append(f"{label}.body")
            continue
        if body.get("ticket_id") != primary.ticket_id or result.ticket_id != primary.ticket_id:
            errors.append(f"{label}.ticket_id")
        for key in ("idempotency_key", "source_inquiry_id", "category", "summary", "draft"):
            if body.get(key) != expected.get(key):
                errors.append(f"{label}.{key}")
        if body.get("synthetic") is not True:
            errors.append(f"{label}.synthetic")
    return errors


class _ReconcileStateChanged(Exception):
    """Another reconciliation or execution changed the row during HTTP lookup."""


class WorkflowService:
    def __init__(
        self,
        settings: Settings,
        *,
        db: Database | None = None,
        provider: ModelProvider | None = None,
        sandbox: SandboxClient | None = None,
    ) -> None:
        self.settings = settings
        settings.ensure_dirs()
        self.db = db or Database(settings.db_path)
        self.provider = provider or build_provider(settings)
        self.sandbox = sandbox or SandboxClient(settings)
        self._recover_incomplete_executions()

    def _recover_incomplete_executions(self) -> None:
        """Convert pre-crash in-flight records into a manually reconcilable state."""
        now = utc_now()
        with self.db.transaction() as conn:
            rows = conn.execute(
                "SELECT id, inquiry_id, request_id FROM executions WHERE state = 'EXECUTING'"
            ).fetchall()
            for row in rows:
                conn.execute(
                    """
                    UPDATE executions SET state = 'EXECUTION_UNCERTAIN',
                        error_code = 'PROCESS_INTERRUPTED', updated_at = ? WHERE id = ?
                    """,
                    (now, row["id"]),
                )
                conn.execute(
                    "UPDATE inquiries SET state = 'EXECUTION_UNCERTAIN', updated_at = ? WHERE id = ?",
                    (now, row["inquiry_id"]),
                )
                append_event(
                    conn,
                    inquiry_id=row["inquiry_id"],
                    event_type="EXECUTION_RECOVERED_AFTER_RESTART",
                    actor="system",
                    payload={
                        "execution_id": row["id"],
                        "request_id": row["request_id"],
                        "error_code": "PROCESS_INTERRUPTED",
                        "from_state": "EXECUTING",
                        "to_state": "EXECUTION_UNCERTAIN",
                    },
                )

    # ------------------------------------------------------------------ helpers
    def load_corpus(self) -> Corpus:
        return load_corpus(self.settings.corpus_dir)

    def load_evidence_contract(self) -> EvidenceContract | None:
        """Load the draft restricted evidence contract only when the flag is on."""
        if not self.settings.restricted_evidence_contract:
            return None
        try:
            return load_evidence_contract(self.settings.evidence_contract_path, self.load_corpus())
        except EvidenceContractError as exc:
            raise AppError(500, "EVIDENCE_CONTRACT_INVALID", "제한 근거 계약이 유효하지 않아 요청을 처리할 수 없습니다.",
                           reason="contract_invalid") from exc

    def _inquiry_row(self, conn, inquiry_id: str):
        return conn.execute("SELECT * FROM inquiries WHERE id = ?", (inquiry_id,)).fetchone()

    def _latest_proposal_row(self, conn, inquiry_id: str):
        return conn.execute(
            "SELECT * FROM proposals WHERE inquiry_id = ? ORDER BY rowid DESC LIMIT 1",
            (inquiry_id,),
        ).fetchone()

    def _proposal_dict(self, conn, row) -> dict[str, Any] | None:
        if row is None:
            return None
        hits = conn.execute(
            "SELECT * FROM retrieval_hits WHERE proposal_id = ? ORDER BY rank", (row["id"],)
        ).fetchall()
        return {
            "id": row["id"],
            "inquiry_id": row["inquiry_id"],
            "model_name": row["model_name"],
            "model_digest": row["model_digest"],
            "prompt_version": row["prompt_version"],
            "corpus_version": row["corpus_version"],
            "corpus_fingerprint": row["corpus_fingerprint"],
            "call_id": row["call_id"],
            "payload": json_loads_or(row["payload_json"], None),
            "raw_preview": row["raw_preview"],
            "hash": row["hash"],
            "gate_status": row["gate_status"],
            "hold_reasons": json_loads_or(row["hold_reasons_json"], []),
            "conflicts": json_loads_or(row["conflicts_json"], []),
            "citations": json_loads_or(row["citations_json"], []),
            "status": row["status"],
            "created_at": row["created_at"],
            "retrieval_hits": [
                {
                    "rank": hit["rank"],
                    "score": hit["score"],
                    "doc_id": hit["doc_id"],
                    "doc_version": hit["doc_version"],
                    "section_id": hit["section_id"],
                    "section_title": hit["section_title"],
                    "quote": hit["quote"],
                    "char_start": hit["char_start"],
                    "char_end": hit["char_end"],
                }
                for hit in hits
            ],
        }

    def _execution_dict(self, conn, row) -> dict[str, Any] | None:
        if row is None:
            return None
        ticket = json_loads_or(row["ticket_json"], None)
        return {
            "id": row["id"],
            "proposal_id": row["proposal_id"],
            "inquiry_id": row["inquiry_id"],
            "idempotency_key": row["idempotency_key"],
            "state": row["state"],
            "ticket_id": row["ticket_id"],
            "ticket": ticket,
            "request_id": row["request_id"],
            "attempts": row["attempts"],
            "last_http_status": row["last_http_status"],
            "error_code": row["error_code"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    def _events(self, conn, inquiry_id: str) -> list[dict[str, Any]]:
        rows = conn.execute(
            "SELECT * FROM events WHERE inquiry_id = ? ORDER BY id", (inquiry_id,)
        ).fetchall()
        return [
            {
                "id": row["id"],
                "inquiry_id": row["inquiry_id"],
                "event_type": row["event_type"],
                "actor": row["actor"],
                "payload": json_loads_or(row["payload_json"], {}),
                "payload_hash": row["payload_hash"],
                "prev_hash": row["prev_hash"],
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    # ------------------------------------------------------------------- intake
    def create_inquiry(self, text: str, synthetic: bool) -> dict[str, Any]:
        if synthetic is not True:
            raise AppError(422, "SYNTHETIC_REQUIRED", "합성 자료 표지(synthetic=true)가 필요합니다.")
        cleaned = text.strip()
        if not cleaned:
            raise AppError(422, "EMPTY_TEXT", "문의 원문이 비어 있습니다.")
        if len(cleaned) > self.settings.max_inquiry_chars:
            raise AppError(422, "TEXT_TOO_LONG", "문의 원문 길이 제한을 초과했습니다.")
        if has_pii_pattern(cleaned):
            raise AppError(422, "PII_DETECTED", "이메일·전화번호·주민등록번호 형태는 등록할 수 없습니다.")
        if not split_questions(cleaned):
            raise AppError(422, "NO_QUESTION", "질문 항목을 찾을 수 없습니다.")
        inquiry_id = "inq_" + uuid.uuid4().hex[:16]
        now = utc_now()
        with self.db.transaction() as conn:
            conn.execute(
                "INSERT INTO inquiries (id, synthetic, text, state, created_at, updated_at) VALUES (?, 1, ?, 'RECEIVED', ?, ?)",
                (inquiry_id, cleaned, now, now),
            )
            append_event(
                conn,
                inquiry_id=inquiry_id,
                event_type="INQUIRY_CREATED",
                actor="system",
                payload={
                    "synthetic": True,
                    "char_count": len(cleaned),
                    "from_state": None,
                    "to_state": "RECEIVED",
                },
            )
        return self.get_inquiry(inquiry_id)["inquiry"]

    def list_inquiries(self) -> list[dict[str, Any]]:
        with self.db.read() as conn:
            rows = conn.execute("SELECT * FROM inquiries ORDER BY created_at DESC, rowid DESC").fetchall()
            result: list[dict[str, Any]] = []
            for row in rows:
                proposal = self._latest_proposal_row(conn, row["id"])
                result.append(
                    {
                        "id": row["id"],
                        "synthetic": bool(row["synthetic"]),
                        "text": row["text"],
                        "state": row["state"],
                        "created_at": row["created_at"],
                        "latest_gate_status": proposal["gate_status"] if proposal else None,
                        "latest_proposal_hash": proposal["hash"] if proposal else None,
                    }
                )
            return result

    def get_inquiry(self, inquiry_id: str) -> dict[str, Any]:
        with self.db.read() as conn:
            inquiry_row = self._inquiry_row(conn, inquiry_id)
            if inquiry_row is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            proposal_row = self._latest_proposal_row(conn, inquiry_id)
            proposal = self._proposal_dict(conn, proposal_row)
            reviews = []
            execution = None
            if proposal is not None:
                review_rows = conn.execute(
                    "SELECT * FROM reviews WHERE proposal_id = ? ORDER BY id", (proposal["id"],)
                ).fetchall()
                reviews = [row_to_dict(row) for row in review_rows]
                exec_row = conn.execute(
                    "SELECT * FROM executions WHERE proposal_id = ?", (proposal["id"],)
                ).fetchone()
                execution = self._execution_dict(conn, exec_row)
            return {
                "inquiry": {
                    "id": inquiry_row["id"],
                    "synthetic": bool(inquiry_row["synthetic"]),
                    "text": inquiry_row["text"],
                    "state": inquiry_row["state"],
                    "created_at": inquiry_row["created_at"],
                    "updated_at": inquiry_row["updated_at"],
                },
                "server_questions": split_questions(inquiry_row["text"]),
                "proposal": proposal,
                "reviews": reviews,
                "execution": execution,
                "events": self._events(conn, inquiry_id),
            }

    def get_events(self, inquiry_id: str) -> list[dict[str, Any]]:
        return self.get_inquiry(inquiry_id)["events"]

    # ------------------------------------------------------------------ propose
    def propose(self, inquiry_id: str) -> dict[str, Any]:
        with self.db.read() as conn:
            inquiry_row = self._inquiry_row(conn, inquiry_id)
            if inquiry_row is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            if inquiry_row["state"] not in {"RECEIVED", "PROPOSED", "HOLD", "REJECTED"}:
                raise AppError(
                    409,
                    "INVALID_STATE",
                    "현재 상태에서는 새 제안을 만들 수 없습니다.",
                    state=inquiry_row["state"],
                )
            text = inquiry_row["text"]

        corpus = self.load_corpus()
        evidence_contract = self.load_evidence_contract()
        questions = split_questions(text)
        hits, _ = select_retrieval_hits(
            corpus,
            text,
            questions,
            focused=self.settings.focused_retrieval,
            top_k=self.settings.max_retrieval_hits,
        )
        try:
            call = self.provider.propose(
                inquiry_id=inquiry_id,
                inquiry_text=text,
                questions=questions,
                hits=hits,
                corpus=corpus,
            )
        except Exception as exc:  # defensive boundary around model adapter
            call = ModelCallResult(
                call_id="error-" + uuid.uuid4().hex[:16],
                model_name=getattr(self.provider, "model_name", self.settings.ollama_model),
                model_digest="unverified",
                prompt_version=self.settings.prompt_version,
                error_code="MODEL_UNAVAILABLE",
                error_detail=f"모델 어댑터 예외: {type(exc).__name__}",
            )
        gate = evaluate_proposal(
            parsed=call.parsed,
            model_error=call.error_code,
            model_error_detail=call.error_detail,
            raw_text=call.raw_text,
            inquiry_text=text,
            questions=questions,
            hits=hits,
            corpus=corpus,
            trusted_draft_segments=call.trusted_draft_segments,
            evidence_contract=evidence_contract,
        )
        model_calls = [call]
        retry_reason = None
        retry = getattr(self.provider, "repropose_missing_action", None)
        if (
            self.settings.model_action_retry
            and callable(retry)
            and {reason["code"] for reason in gate.reasons} == {"NO_TICKET_ACTION"}
        ):
            retry_reason = "NO_TICKET_ACTION"
            try:
                second_call = retry(
                    inquiry_id=inquiry_id,
                    inquiry_text=text,
                    questions=questions,
                    hits=hits,
                    corpus=corpus,
                )
            except Exception as exc:  # defensive boundary around optional retry
                second_call = ModelCallResult(
                    call_id="error-" + uuid.uuid4().hex[:16],
                    model_name=call.model_name,
                    model_digest=call.model_digest,
                    prompt_version=call.prompt_version + "+action-retry-v1",
                    error_code="MODEL_UNAVAILABLE",
                    error_detail=f"모델 재제안 예외: {type(exc).__name__}",
                )
            model_calls.append(second_call)
            call = second_call
            gate = evaluate_proposal(
                parsed=call.parsed,
                model_error=call.error_code,
                model_error_detail=call.error_detail,
                raw_text=call.raw_text,
                inquiry_text=text,
                questions=questions,
                hits=hits,
                corpus=corpus,
                evidence_contract=evidence_contract,
            )
        proposal_id = "prop_" + uuid.uuid4().hex[:16]
        now = utc_now()
        new_state = "PROPOSED" if gate.passed else "HOLD"
        payload_json = (
            json.dumps(gate.payload, ensure_ascii=False, sort_keys=True)
            if gate.payload is not None
            else None
        )
        with self.db.transaction() as conn:
            current = self._inquiry_row(conn, inquiry_id)
            if current is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            if current["state"] not in {"RECEIVED", "PROPOSED", "HOLD", "REJECTED"}:
                raise AppError(
                    409,
                    "INVALID_STATE",
                    "다른 요청이 상태를 변경해 새 제안을 만들 수 없습니다.",
                    state=current["state"],
                )
            conn.execute(
                "UPDATE proposals SET status = 'SUPERSEDED' WHERE inquiry_id = ? AND status != 'SUPERSEDED'",
                (inquiry_id,),
            )
            conn.execute(
                """
                INSERT INTO proposals (
                    id, inquiry_id, model_name, model_digest, prompt_version, corpus_version,
                    corpus_fingerprint, call_id, payload_json, raw_preview, hash, gate_status,
                    hold_reasons_json, conflicts_json, citations_json, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    proposal_id,
                    inquiry_id,
                    call.model_name,
                    call.model_digest,
                    call.prompt_version,
                    corpus.version,
                    corpus.fingerprint,
                    call.call_id,
                    payload_json,
                    (call.raw_text or "")[:1000] or None,
                    gate.proposal_hash,
                    gate.gate_status,
                    json.dumps(gate.reasons, ensure_ascii=False),
                    json.dumps(gate.conflicts, ensure_ascii=False),
                    json.dumps(gate.citations, ensure_ascii=False),
                    "ACTIVE" if gate.passed else "HELD",
                    now,
                ),
            )
            for hit in hits:
                conn.execute(
                    """
                    INSERT INTO retrieval_hits (proposal_id, rank, score, doc_id, doc_version,
                        section_id, section_title, quote, char_start, char_end)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                    """,
                    (
                        proposal_id,
                        hit.rank,
                        hit.score,
                        hit.doc_id,
                        hit.doc_version,
                        hit.section_id,
                        hit.section_title,
                        hit.quote,
                        len(hit.quote),
                    ),
                )
            conn.execute(
                "UPDATE inquiries SET state = ?, updated_at = ? WHERE id = ?",
                (new_state, now, inquiry_id),
            )
            append_event(
                conn,
                inquiry_id=inquiry_id,
                event_type="PROPOSAL_CREATED",
                actor="system",
                payload={
                    "proposal_id": proposal_id,
                    "proposal_hash": gate.proposal_hash,
                    "gate_status": gate.gate_status,
                    "hold_reason_codes": sorted({item["code"] for item in gate.reasons}),
                    "model_name": call.model_name,
                    "model_digest": call.model_digest,
                    "prompt_version": call.prompt_version,
                    "call_id": call.call_id,
                    "evidence_contract": evidence_contract.snapshot() if evidence_contract is not None else None,
                    "latency_ms": round(sum(item.latency_ms for item in model_calls), 2),
                    "retry_reason": retry_reason,
                    "model_attempts": [
                        {
                            "call_id": item.call_id,
                            "model_name": item.model_name,
                            "model_digest": item.model_digest,
                            "prompt_version": item.prompt_version,
                            "latency_ms": round(item.latency_ms, 2),
                            "error_code": item.error_code,
                            **({"phase_diagnostic": item.phase_diagnostic.to_record()}
                               if isinstance(item.phase_diagnostic, ModelPhaseDiagnostic) else {}),
                            **({"composition_diagnostic": item.composition_diagnostic.to_record()}
                               if isinstance(item.composition_diagnostic, CompositionDiagnostic) else {}),
                            **({"http_boundary_diagnostic": item.http_boundary_diagnostic.to_record()}
                               if isinstance(item.http_boundary_diagnostic, ModelHttpBoundaryDiagnostic) else {}),
                        }
                        for item in model_calls
                    ],
                    "from_state": current["state"],
                    "to_state": new_state,
                },
            )
        return self.get_inquiry(inquiry_id)

    # ------------------------------------------------------------------- review
    def review(
        self,
        inquiry_id: str,
        reviewer_id: str,
        decision: str,
        proposal_hash: str,
    ) -> dict[str, Any]:
        now = utc_now()
        pending_error: AppError | None = None
        with self.db.transaction() as conn:
            inquiry_row = self._inquiry_row(conn, inquiry_id)
            if inquiry_row is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            proposal_row = self._latest_proposal_row(conn, inquiry_id)
            if proposal_row is None:
                raise AppError(409, "NO_PROPOSAL", "제안이 없습니다.")
            state = inquiry_row["state"]
            if state not in {"PROPOSED", "HOLD"}:
                raise AppError(409, "INVALID_STATE", "현재 상태에서는 검토할 수 없습니다.", state=state)
            if proposal_hash != proposal_row["hash"]:
                raise AppError(
                    409,
                    "PROPOSAL_HASH_MISMATCH",
                    "검토 대상 제안 해시가 현재 제안과 다릅니다.",
                    current_hash=proposal_row["hash"],
                )
            if decision == "APPROVE":
                if proposal_row["gate_status"] != "PASS" or state != "PROPOSED":
                    raise AppError(
                        409,
                        "GATE_HOLD_BLOCKS_APPROVAL",
                        "게이트 보류 상태의 제안은 승인할 수 없습니다.",
                    )
                corpus = self.load_corpus()
                if proposal_row["corpus_fingerprint"] != corpus.fingerprint:
                    raise AppError(
                        409,
                        "CORPUS_CHANGED",
                        "승인 전에 근거 문서 버전이 바뀌어 재제안이 필요합니다.",
                    )
            else:
                corpus = self.load_corpus()
            payload = json_loads_or(proposal_row["payload_json"], None)
            enriched_citations = json_loads_or(proposal_row["citations_json"], [])
            versions = cited_document_versions(enriched_citations)
            tool_hash = tool_args_hash(effective_ticket_args(payload))
            evidence_contract = self.load_evidence_contract()
            binding = approval_binding(
                inquiry_id=inquiry_id,
                proposal_hash=proposal_row["hash"],
                doc_versions=versions,
                corpus_fingerprint=corpus.fingerprint,
                tool_hash=tool_hash,
                reviewer_id=reviewer_id,
                evidence_contract_fingerprint=(
                    evidence_contract.fingerprint if evidence_contract is not None else None
                ),
            )
            to_state = {"APPROVE": "APPROVED", "REJECT": "REJECTED", "HOLD": "HOLD"}[decision]
            cursor = conn.execute(
                """
                INSERT INTO reviews (proposal_id, reviewer_id, decision, bound_hash, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (proposal_row["id"], reviewer_id, decision, binding["bound_hash"], now),
            )
            review_id = int(cursor.lastrowid)
            conn.execute(
                "UPDATE inquiries SET state = ?, updated_at = ? WHERE id = ?",
                (to_state, now, inquiry_id),
            )
            append_event(
                conn,
                inquiry_id=inquiry_id,
                event_type="REVIEW_RECORDED",
                actor=reviewer_id,
                payload={
                    "review_id": review_id,
                    "proposal_id": proposal_row["id"],
                    "decision": decision,
                    "proposal_hash": proposal_row["hash"],
                    "bound_hash": binding["bound_hash"],
                    "from_state": state,
                    "to_state": to_state,
                },
            )
        if pending_error:
            raise pending_error
        return self.get_inquiry(inquiry_id)

    # ------------------------------------------------------------------ execute
    def _validate_execution_approval(
        self,
        conn,
        *,
        inquiry: Any,
        proposal_row: Any,
        corpus: Corpus,
        reviewer_id: str,
    ) -> tuple[dict[str, Any] | None, dict[str, Any] | None, list[str]]:
        payload = json_loads_or(proposal_row["payload_json"], None)
        stale_reasons: list[str] = []
        if payload is not None and hash_json(payload) != proposal_row["hash"]:
            stale_reasons.append("PROPOSAL_PAYLOAD_MISMATCH")
        ticket_action = payload.get("ticket_action") if isinstance(payload, dict) else None
        if not isinstance(ticket_action, dict):
            if stale_reasons:
                return payload, None, stale_reasons
            raise AppError(409, "NO_TICKET_ACTION", "실행할 티켓 명령이 제안에 없습니다.")
        review_row = conn.execute(
            "SELECT * FROM reviews WHERE proposal_id = ? AND decision = 'APPROVE' ORDER BY id DESC LIMIT 1",
            (proposal_row["id"],),
        ).fetchone()
        if review_row is None:
            raise AppError(409, "NO_VALID_APPROVAL", "유효한 승인이 없습니다.")
        if review_row["reviewer_id"] != reviewer_id:
            raise AppError(
                409,
                "REVIEWER_MISMATCH",
                "승인한 검토자와 실행 요청한 검토자가 다릅니다.",
            )
        enriched_citations = json_loads_or(proposal_row["citations_json"], [])
        versions = cited_document_versions(enriched_citations)
        evidence_contract = self.load_evidence_contract()
        binding = approval_binding(
            inquiry_id=inquiry["id"],
            proposal_hash=proposal_row["hash"],
            doc_versions=versions,
            corpus_fingerprint=corpus.fingerprint,
            tool_hash=tool_args_hash(effective_ticket_args(payload)),
            reviewer_id=reviewer_id,
            evidence_contract_fingerprint=(
                evidence_contract.fingerprint if evidence_contract is not None else None
            ),
        )
        if proposal_row["gate_status"] != "PASS":
            stale_reasons.append("GATE_NOT_PASS")
        if proposal_row["corpus_fingerprint"] != corpus.fingerprint:
            stale_reasons.append("CORPUS_CHANGED")
        if binding["bound_hash"] != review_row["bound_hash"]:
            stale_reasons.append("APPROVAL_BINDING_MISMATCH")
        if stale_reasons:
            return payload, ticket_action, stale_reasons
        return payload, ticket_action, []

    @staticmethod
    def _expected_ticket_from_proposal(
        proposal_row: Any, inquiry_id: str, idempotency_key: str
    ) -> dict[str, Any] | None:
        payload = json_loads_or(proposal_row["payload_json"], None)
        if not isinstance(payload, dict) or hash_json(payload) != proposal_row["hash"]:
            return None
        action = effective_ticket_args(payload)
        if action is None or action.get("command") != "create_ticket":
            return None
        return {
            "idempotency_key": idempotency_key,
            "source_inquiry_id": inquiry_id,
            "category": action["category"],
            "summary": action["summary"],
            "draft": action["draft"],
        }

    def execute(self, inquiry_id: str, reviewer_id: str, idempotency_key: str) -> dict[str, Any]:
        if not IDEMPOTENCY_KEY_PATTERN.match(idempotency_key or ""):
            raise AppError(
                422,
                "INVALID_IDEMPOTENCY_KEY",
                "멱등키는 4~128자의 영문·숫자·._:- 문자여야 합니다.",
            )
        corpus = self.load_corpus()
        now = utc_now()
        pending_error: AppError | None = None
        action_payload: dict[str, Any] | None = None
        execution_id: str | None = None
        request_id: str | None = None
        prior_attempts = 0

        with self.db.transaction() as conn:
            inquiry_row = self._inquiry_row(conn, inquiry_id)
            if inquiry_row is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            proposal_row = self._latest_proposal_row(conn, inquiry_id)
            if proposal_row is None:
                raise AppError(409, "NO_PROPOSAL", "제안이 없습니다.")
            exec_row = conn.execute(
                "SELECT * FROM executions WHERE proposal_id = ?", (proposal_row["id"],)
            ).fetchone()
            key_row = conn.execute(
                "SELECT * FROM executions WHERE idempotency_key = ?", (idempotency_key,)
            ).fetchone()
            if key_row is not None and key_row["proposal_id"] != proposal_row["id"]:
                raise AppError(
                    409,
                    "IDEMPOTENCY_KEY_CONFLICT",
                    "다른 제안에서 사용한 멱등키입니다.",
                )
            if exec_row is not None:
                if exec_row["idempotency_key"] != idempotency_key:
                    raise AppError(
                        409,
                        "IDEMPOTENCY_KEY_CONFLICT",
                        "이미 다른 멱등키로 실행 기록이 있는 제안입니다.",
                        existing_idempotency_key=exec_row["idempotency_key"],
                    )
                if exec_row["state"] == "EXECUTED":
                    return {**self.get_inquiry(inquiry_id), "duplicate": True}
                if exec_row["state"] == "EXECUTING":
                    raise AppError(409, "EXECUTION_IN_PROGRESS", "실행이 진행 중입니다.")
                if exec_row["state"] == "EXECUTION_UNCERTAIN":
                    raise AppError(
                        409,
                        "RECONCILE_REQUIRED",
                        "결과가 불확실한 실행은 먼저 조회로 재조정해야 합니다.",
                    )
                if exec_row["state"] == "FAILED" and (
                    exec_row["error_code"] != "RECONCILED_NOT_FOUND"
                    or inquiry_row["state"] != "APPROVED"
                ):
                    raise AppError(
                        409,
                        "RECONCILE_REQUIRED",
                        "실패한 실행은 재조정으로 미생성을 확인한 뒤 같은 멱등키로만 재시도할 수 있습니다.",
                        error_code=exec_row["error_code"],
                    )
                prior_attempts = int(exec_row["attempts"] or 0)
            else:
                if inquiry_row["state"] != "APPROVED":
                    raise AppError(
                        409,
                        "NOT_APPROVED",
                        "승인된 제안만 실행할 수 있습니다.",
                        state=inquiry_row["state"],
                    )

            payload, ticket_action, stale_reasons = self._validate_execution_approval(
                conn,
                inquiry=inquiry_row,
                proposal_row=proposal_row,
                corpus=corpus,
                reviewer_id=reviewer_id,
            )
            if stale_reasons:
                conn.execute(
                    "UPDATE inquiries SET state = 'HOLD', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="APPROVAL_INVALIDATED",
                    actor="system",
                    payload={
                        "proposal_id": proposal_row["id"],
                        "reasons": stale_reasons,
                        "reviewer_id": reviewer_id,
                        "from_state": inquiry_row["state"],
                        "to_state": "HOLD",
                    },
                )
                pending_error = AppError(
                    409,
                    "APPROVAL_INVALIDATED",
                    "승인 이후 제안·근거 문서·도구 인자가 바뀌어 재검토가 필요합니다.",
                    reasons=stale_reasons,
                )
            else:
                assert ticket_action is not None
                request_id = "req_" + uuid.uuid4().hex[:16]
                if exec_row is None:
                    execution_id = "exec_" + uuid.uuid4().hex[:16]
                    conn.execute(
                        """
                        INSERT INTO executions (id, proposal_id, inquiry_id, idempotency_key, state,
                            request_id, attempts, created_at, updated_at)
                        VALUES (?, ?, ?, ?, 'EXECUTING', ?, 0, ?, ?)
                        """,
                        (
                            execution_id,
                            proposal_row["id"],
                            inquiry_id,
                            idempotency_key,
                            request_id,
                            now,
                            now,
                        ),
                    )
                    event_type = "EXECUTION_REQUESTED"
                else:
                    execution_id = exec_row["id"]
                    conn.execute(
                        """
                        UPDATE executions SET state = 'EXECUTING', request_id = ?, error_code = NULL,
                            last_http_status = NULL, updated_at = ?
                        WHERE id = ?
                        """,
                        (request_id, now, execution_id),
                    )
                    event_type = "EXECUTION_RETRY_REQUESTED"
                conn.execute(
                    "UPDATE inquiries SET state = 'EXECUTING', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type=event_type,
                    actor=reviewer_id,
                    payload={
                        "execution_id": execution_id,
                        "proposal_id": proposal_row["id"],
                        "idempotency_key": idempotency_key,
                        "request_id": request_id,
                        "from_state": inquiry_row["state"],
                        "to_state": "EXECUTING",
                    },
                )
                action_payload = {
                    "idempotency_key": idempotency_key,
                    "category": ticket_action["category"],
                    "summary": ticket_action["summary"],
                    "draft": payload["draft"],
                    "source_inquiry_id": inquiry_id,
                }

        if pending_error is not None:
            raise pending_error
        assert action_payload is not None and execution_id is not None and request_id is not None

        result = self.sandbox.create_ticket(action_payload, request_id=request_id)
        return self._finalize_execution(
            inquiry_id=inquiry_id,
            execution_id=execution_id,
            idempotency_key=idempotency_key,
            expected_ticket=action_payload,
            prior_attempts=prior_attempts,
            result=result,
        )

    def _finalize_execution(
        self,
        *,
        inquiry_id: str,
        execution_id: str,
        idempotency_key: str,
        expected_ticket: dict[str, Any],
        prior_attempts: int,
        result: SandboxCallResult,
    ) -> dict[str, Any]:
        now = utc_now()
        if result.outcome == "success" and result.ticket_id:
            get_result = self.sandbox.get_ticket(
                result.ticket_id, request_id="get_" + uuid.uuid4().hex[:12]
            )
            verified = get_result.outcome == "success"
            identity_errors = ticket_identity_errors(result, get_result, expected_ticket) if verified else []
            if not verified or identity_errors:
                error_code = "TICKET_IDENTITY_MISMATCH" if identity_errors else "TICKET_GET_VERIFICATION_FAILED"
                with self.db.transaction() as conn:
                    conn.execute(
                        """
                        UPDATE executions SET state = 'EXECUTION_UNCERTAIN', ticket_id = ?,
                            ticket_json = NULL, attempts = ?, last_http_status = ?,
                            error_code = ?, updated_at = ?
                        WHERE id = ?
                        """,
                        (
                            result.ticket_id,
                            prior_attempts + result.attempts,
                            get_result.status_code or result.status_code,
                            error_code,
                            now,
                            execution_id,
                        ),
                    )
                    conn.execute(
                        "UPDATE inquiries SET state = 'EXECUTION_UNCERTAIN', updated_at = ? WHERE id = ?",
                        (now, inquiry_id),
                    )
                    append_event(
                        conn,
                        inquiry_id=inquiry_id,
                        event_type=error_code,
                        actor="system",
                        payload={
                            "execution_id": execution_id,
                            "ticket_id": result.ticket_id,
                            "post_status": result.status_code,
                            "get_status": get_result.status_code,
                            "get_error_code": get_result.error_code,
                            "identity_fields": identity_errors,
                            "request_id": result.request_id,
                            "from_state": "EXECUTING",
                            "to_state": "EXECUTION_UNCERTAIN",
                        },
                    )
                return {**self.get_inquiry(inquiry_id), "duplicate": result.duplicate}
            ticket = get_result.body
            with self.db.transaction() as conn:
                conn.execute(
                    """
                    UPDATE executions SET state = 'EXECUTED', ticket_id = ?, ticket_json = ?,
                        attempts = ?, last_http_status = ?, error_code = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        result.ticket_id,
                        json.dumps(ticket, ensure_ascii=False) if ticket else None,
                        prior_attempts + result.attempts,
                        result.status_code,
                        now,
                        execution_id,
                    ),
                )
                conn.execute(
                    "UPDATE inquiries SET state = 'EXECUTED', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="TICKET_CREATED",
                    actor="system",
                    payload={
                        "execution_id": execution_id,
                        "ticket_id": result.ticket_id,
                        "duplicate": result.duplicate,
                        "http_status": result.status_code,
                        "get_verified": verified,
                        "get_status": get_result.status_code,
                        "request_id": result.request_id,
                        "attempts": prior_attempts + result.attempts,
                        "from_state": "EXECUTING",
                        "to_state": "EXECUTED",
                    },
                )
            return {**self.get_inquiry(inquiry_id), "duplicate": result.duplicate}

        if result.outcome == "failed":
            with self.db.transaction() as conn:
                conn.execute(
                    """
                    UPDATE executions SET state = 'FAILED', attempts = ?, last_http_status = ?,
                        error_code = ?, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        prior_attempts + result.attempts,
                        result.status_code,
                        result.error_code or "SANDBOX_FAILED",
                        now,
                        execution_id,
                    ),
                )
                conn.execute(
                    "UPDATE inquiries SET state = 'FAILED', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="EXECUTION_FAILED",
                    actor="system",
                    payload={
                        "execution_id": execution_id,
                        "error_code": result.error_code,
                        "error_detail": result.error_detail,
                        "http_status": result.status_code,
                        "request_id": result.request_id,
                        "attempts": prior_attempts + result.attempts,
                        "from_state": "EXECUTING",
                        "to_state": "FAILED",
                    },
                )
            return {**self.get_inquiry(inquiry_id), "duplicate": False}

        # Ambiguous outcome: never create a new ticket automatically; query by idempotency key.
        reconcile_result = self.sandbox.get_by_key(
            idempotency_key, request_id="rec_" + uuid.uuid4().hex[:12]
        )
        if reconcile_result.outcome == "success" and reconcile_result.ticket_id:
            get_result = self.sandbox.get_ticket(
                reconcile_result.ticket_id, request_id="get_" + uuid.uuid4().hex[:12]
            )
            if get_result.outcome != "success":
                reconcile_result = SandboxCallResult(
                    outcome="failed",
                    status_code=get_result.status_code,
                    error_code="TICKET_GET_VERIFICATION_FAILED",
                    error_detail=get_result.error_code,
                    request_id=get_result.request_id,
                )
            else:
                identity_errors = ticket_identity_errors(reconcile_result, get_result, expected_ticket)
                if identity_errors:
                    reconcile_result = SandboxCallResult(
                        outcome="failed",
                        status_code=get_result.status_code,
                        error_code="TICKET_IDENTITY_MISMATCH",
                        error_detail=",".join(identity_errors),
                        request_id=get_result.request_id,
                    )
        if reconcile_result.outcome == "success" and reconcile_result.ticket_id:
            ticket = get_result.body
            with self.db.transaction() as conn:
                conn.execute(
                    """
                    UPDATE executions SET state = 'EXECUTED', ticket_id = ?, ticket_json = ?,
                        attempts = ?, last_http_status = ?, error_code = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        reconcile_result.ticket_id,
                        json.dumps(ticket, ensure_ascii=False) if ticket else None,
                        prior_attempts + result.attempts,
                        result.status_code,
                        now,
                        execution_id,
                    ),
                )
                conn.execute(
                    "UPDATE inquiries SET state = 'EXECUTED', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="TICKET_RECONCILED",
                    actor="system",
                    payload={
                        "execution_id": execution_id,
                        "ticket_id": reconcile_result.ticket_id,
                        "trigger_error_code": result.error_code,
                        "reconcile_request_id": reconcile_result.request_id,
                        "request_id": result.request_id,
                        "attempts": prior_attempts + result.attempts,
                        "from_state": "EXECUTING",
                        "to_state": "EXECUTED",
                    },
                )
            return {**self.get_inquiry(inquiry_id), "duplicate": False}

        if reconcile_result.outcome == "not_found":
            with self.db.transaction() as conn:
                conn.execute(
                    """
                    UPDATE executions SET state = 'FAILED', attempts = ?, last_http_status = ?,
                        error_code = 'RECONCILED_NOT_FOUND', updated_at = ?
                    WHERE id = ?
                    """,
                    (prior_attempts + result.attempts, result.status_code, now, execution_id),
                )
                conn.execute(
                    "UPDATE inquiries SET state = 'APPROVED', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="EXECUTION_RECONCILED_NOT_FOUND",
                    actor="system",
                    payload={
                        "execution_id": execution_id,
                        "trigger_error_code": result.error_code,
                        "http_status": result.status_code,
                        "reconcile_request_id": reconcile_result.request_id,
                        "request_id": result.request_id,
                        "attempts": prior_attempts + result.attempts,
                        "from_state": "EXECUTING",
                        "to_state": "APPROVED",
                    },
                )
            return {**self.get_inquiry(inquiry_id), "duplicate": False}

        with self.db.transaction() as conn:
            conn.execute(
                """
                UPDATE executions SET state = 'EXECUTION_UNCERTAIN', attempts = ?, last_http_status = ?,
                    error_code = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    prior_attempts + result.attempts,
                    result.status_code,
                    reconcile_result.error_code or result.error_code or "RECONCILE_FAILED",
                    now,
                    execution_id,
                ),
            )
            conn.execute(
                "UPDATE inquiries SET state = 'EXECUTION_UNCERTAIN', updated_at = ? WHERE id = ?",
                (now, inquiry_id),
            )
            append_event(
                conn,
                inquiry_id=inquiry_id,
                event_type="EXECUTION_UNCERTAIN",
                actor="system",
                payload={
                    "execution_id": execution_id,
                    "error_code": reconcile_result.error_code or result.error_code,
                    "error_detail": result.error_detail,
                    "http_status": result.status_code,
                    "request_id": result.request_id,
                    "reconcile_error_code": reconcile_result.error_code,
                    "attempts": prior_attempts + result.attempts,
                    "from_state": "EXECUTING",
                    "to_state": "EXECUTION_UNCERTAIN",
                },
            )
        return {**self.get_inquiry(inquiry_id), "duplicate": False}

    # ---------------------------------------------------------------- reconcile
    def reconcile(self, inquiry_id: str, reviewer_id: str) -> dict[str, Any]:
        try:
            return self._reconcile_once(inquiry_id, reviewer_id)
        except _ReconcileStateChanged:
            current = self.get_inquiry(inquiry_id)
            return {**current, "duplicate": current["inquiry"]["state"] == "EXECUTED"}

    @staticmethod
    def _require_reconcile_state(conn, execution_id: str, *, allow_not_found_failure: bool = False) -> str:
        row = conn.execute(
            """
            SELECT executions.state, executions.error_code, inquiries.state AS inquiry_state
            FROM executions JOIN inquiries ON inquiries.id = executions.inquiry_id
            WHERE executions.id = ?
            """,
            (execution_id,),
        ).fetchone()
        if row is None:
            raise _ReconcileStateChanged()
        if row["state"] == "EXECUTION_UNCERTAIN":
            return "EXECUTION_UNCERTAIN"
        if (
            allow_not_found_failure
            and row["state"] == "FAILED"
            and row["error_code"] == "RECONCILED_NOT_FOUND"
            and row["inquiry_state"] == "APPROVED"
        ):
            return "APPROVED"
        raise _ReconcileStateChanged()

    def _reconcile_once(self, inquiry_id: str, reviewer_id: str) -> dict[str, Any]:
        with self.db.read() as conn:
            inquiry_row = self._inquiry_row(conn, inquiry_id)
            if inquiry_row is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            proposal_row = self._latest_proposal_row(conn, inquiry_id)
            if proposal_row is None:
                raise AppError(409, "NO_PROPOSAL", "제안이 없습니다.")
            exec_row = conn.execute(
                "SELECT * FROM executions WHERE proposal_id = ?", (proposal_row["id"],)
            ).fetchone()
            if exec_row is None:
                raise AppError(409, "NO_EXECUTION", "실행 기록이 없습니다.")
            if exec_row["state"] == "EXECUTED":
                return {**self.get_inquiry(inquiry_id), "duplicate": True}
            if exec_row["state"] != "EXECUTION_UNCERTAIN":
                raise AppError(
                    409,
                    "RECONCILE_NOT_REQUIRED",
                    "불확실 상태의 실행만 재조정할 수 있습니다.",
                    execution_state=exec_row["state"],
                )
            idempotency_key = exec_row["idempotency_key"]
            execution_id = exec_row["id"]
            expected_ticket = self._expected_ticket_from_proposal(
                proposal_row, inquiry_id, idempotency_key
            )

        result = self.sandbox.get_by_key(
            idempotency_key, request_id="rec_" + uuid.uuid4().hex[:12]
        )
        if result.outcome == "not_found" and exec_row["error_code"] == "TICKET_IDENTITY_MISMATCH":
            result = SandboxCallResult(
                outcome="failed",
                status_code=result.status_code,
                error_code="TICKET_IDENTITY_MISMATCH",
                error_detail="티켓 동일성 불일치 뒤 단일 404로 재실행을 허용하지 않습니다.",
                request_id=result.request_id,
            )
        now = utc_now()
        if result.outcome == "success" and result.ticket_id:
            get_result = self.sandbox.get_ticket(
                result.ticket_id, request_id="get_" + uuid.uuid4().hex[:12]
            )
            if get_result.outcome != "success":
                result = SandboxCallResult(
                    outcome="failed",
                    status_code=get_result.status_code,
                    error_code="TICKET_GET_VERIFICATION_FAILED",
                    error_detail=get_result.error_code,
                    request_id=get_result.request_id,
                )
            else:
                identity_errors = ticket_identity_errors(result, get_result, expected_ticket)
                if identity_errors:
                    result = SandboxCallResult(
                        outcome="failed",
                        status_code=get_result.status_code,
                        error_code="TICKET_IDENTITY_MISMATCH",
                        error_detail=",".join(identity_errors),
                        request_id=get_result.request_id,
                    )
        if result.outcome == "success" and result.ticket_id:
            ticket = get_result.body
            with self.db.transaction() as conn:
                from_state = self._require_reconcile_state(
                    conn, execution_id, allow_not_found_failure=True
                )
                conn.execute(
                    """
                    UPDATE executions SET state = 'EXECUTED', ticket_id = ?, ticket_json = ?,
                        error_code = NULL, updated_at = ?
                    WHERE id = ?
                    """,
                    (
                        result.ticket_id,
                        json.dumps(ticket, ensure_ascii=False) if ticket else None,
                        now,
                        execution_id,
                    ),
                )
                conn.execute(
                    "UPDATE inquiries SET state = 'EXECUTED', updated_at = ? WHERE id = ?",
                    (now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="TICKET_RECONCILED",
                    actor=reviewer_id,
                    payload={
                        "execution_id": execution_id,
                        "ticket_id": result.ticket_id,
                        "reconcile_request_id": result.request_id,
                        "manual": True,
                        "from_state": from_state,
                        "to_state": "EXECUTED",
                    },
                )
            return {**self.get_inquiry(inquiry_id), "duplicate": False}

        if result.outcome == "not_found":
            corpus = self.load_corpus()
            pending_error: AppError | None = None
            with self.db.transaction() as conn:
                self._require_reconcile_state(conn, execution_id)
                inquiry_row = self._inquiry_row(conn, inquiry_id)
                proposal_row = self._latest_proposal_row(conn, inquiry_id)
                approval_ok = True
                try:
                    _, _, stale_reasons = self._validate_execution_approval(
                        conn,
                        inquiry=inquiry_row,
                        proposal_row=proposal_row,
                        corpus=corpus,
                        reviewer_id=reviewer_id,
                    )
                except AppError:
                    stale_reasons = []
                    approval_ok = False
                conn.execute(
                    """
                    UPDATE executions SET state = 'FAILED', error_code = 'RECONCILED_NOT_FOUND',
                        updated_at = ?
                    WHERE id = ?
                    """,
                    (now, execution_id),
                )
                to_state = "APPROVED" if approval_ok and not stale_reasons else "HOLD"
                conn.execute(
                    "UPDATE inquiries SET state = ?, updated_at = ? WHERE id = ?",
                    (to_state, now, inquiry_id),
                )
                append_event(
                    conn,
                    inquiry_id=inquiry_id,
                    event_type="EXECUTION_RECONCILED_NOT_FOUND",
                    actor=reviewer_id,
                    payload={
                        "execution_id": execution_id,
                        "reconcile_request_id": result.request_id,
                        "manual": True,
                        "from_state": "EXECUTION_UNCERTAIN",
                        "to_state": to_state,
                    },
                )
                if stale_reasons:
                    append_event(
                        conn,
                        inquiry_id=inquiry_id,
                        event_type="APPROVAL_INVALIDATED",
                        actor="system",
                        payload={
                            "proposal_id": proposal_row["id"],
                            "reasons": stale_reasons,
                            "reviewer_id": reviewer_id,
                            "from_state": to_state,
                            "to_state": "HOLD",
                        },
                    )
                    pending_error = AppError(
                        409,
                        "APPROVAL_INVALIDATED",
                        "재조정 중 승인 결속이 무효화되어 재검토가 필요합니다.",
                        reasons=stale_reasons,
                    )
            if pending_error:
                raise pending_error
            return {**self.get_inquiry(inquiry_id), "duplicate": False}

        pending_error = AppError(
            409,
            "RECONCILE_FAILED",
            "샌드박스 조회에 실패해 불확실 상태를 유지합니다.",
            error_code=result.error_code,
        )
        with self.db.transaction() as conn:
            self._require_reconcile_state(conn, execution_id)
            conn.execute(
                "UPDATE executions SET error_code = ?, updated_at = ? WHERE id = ?",
                (result.error_code or "RECONCILE_FAILED", now, execution_id),
            )
            append_event(
                conn,
                inquiry_id=inquiry_id,
                event_type="RECONCILE_FAILED",
                actor=reviewer_id,
                payload={
                    "execution_id": execution_id,
                    "error_code": result.error_code,
                    "reconcile_request_id": result.request_id,
                    "from_state": "EXECUTION_UNCERTAIN",
                    "to_state": "EXECUTION_UNCERTAIN",
                },
            )
        raise pending_error

    # ------------------------------------------------------------------- ticket
    def get_ticket(self, inquiry_id: str) -> dict[str, Any]:
        with self.db.read() as conn:
            inquiry_row = self._inquiry_row(conn, inquiry_id)
            if inquiry_row is None:
                raise AppError(404, "INQUIRY_NOT_FOUND", "문의를 찾을 수 없습니다.")
            proposal_row = self._latest_proposal_row(conn, inquiry_id)
            if proposal_row is None:
                raise AppError(409, "NO_PROPOSAL", "제안이 없습니다.")
            exec_row = conn.execute(
                "SELECT * FROM executions WHERE proposal_id = ?", (proposal_row["id"],)
            ).fetchone()
            if exec_row is None or not exec_row["ticket_id"]:
                raise AppError(409, "NO_TICKET", "생성된 티켓이 없습니다.")
            ticket_id = exec_row["ticket_id"]
            stored = json_loads_or(exec_row["ticket_json"], None)
            execution_id = exec_row["id"]
            expected_ticket = self._expected_ticket_from_proposal(
                proposal_row, inquiry_id, exec_row["idempotency_key"]
            )
        live = self.sandbox.get_ticket(ticket_id, request_id="ui_" + uuid.uuid4().hex[:12])
        if live.outcome == "success" and live.body:
            stored_result = SandboxCallResult(
                outcome="success", ticket_id=ticket_id, body=stored
            )
            if not ticket_identity_errors(stored_result, live, expected_ticket):
                return {
                    "ticket": live.body,
                    "live": True,
                    "execution_id": execution_id,
                    "http_status": live.status_code,
                }
            return {
                "ticket": stored,
                "live": False,
                "execution_id": execution_id,
                "error_code": "TICKET_IDENTITY_MISMATCH",
                "http_status": live.status_code,
            }
        return {
            "ticket": stored,
            "live": False,
            "execution_id": execution_id,
            "error_code": live.error_code,
            "http_status": live.status_code,
        }


def build_safe_sandbox_url_check(url: str) -> str:
    """Helper used by health/diagnostic code to validate the configured sandbox target."""
    try:
        target = validate_loopback_url(url, expected_port=base_port(url))
        return target.normalized_base
    except SafeHttpError as exc:
        return f"UNSAFE:{exc.code}"
