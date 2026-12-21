"""Sandbox ticket API: idempotent synthetic ticket records only."""

from __future__ import annotations

import contextlib
import hmac
import os
import sqlite3
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

from app.gateway_proof import verify_gateway_request

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SANDBOX_DB = PROJECT_ROOT / "data" / "sandbox_tickets.db"
DEFAULT_SANDBOX_TOKEN = "local-sandbox-token"

Category = Literal["shipping", "refund", "exchange", "order_change", "product", "other"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id TEXT PRIMARY KEY,
    idempotency_key TEXT NOT NULL UNIQUE,
    category TEXT NOT NULL,
    summary TEXT NOT NULL,
    draft TEXT NOT NULL,
    source_inquiry_id TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'OPEN',
    synthetic INTEGER NOT NULL CHECK (synthetic = 1),
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tickets_key ON tickets(idempotency_key);

CREATE TABLE IF NOT EXISTS ticket_post_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    source_inquiry_id TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ticket_post_attempts_inquiry
ON ticket_post_attempts(source_inquiry_id);

CREATE TRIGGER IF NOT EXISTS ticket_post_attempts_no_update
BEFORE UPDATE ON ticket_post_attempts
BEGIN
    SELECT RAISE(ABORT, 'sandbox post attempts are append-only');
END;

CREATE TRIGGER IF NOT EXISTS ticket_post_attempts_no_delete
BEFORE DELETE ON ticket_post_attempts
BEGIN
    SELECT RAISE(ABORT, 'sandbox post attempts are append-only');
END;

CREATE TRIGGER IF NOT EXISTS tickets_no_update
BEFORE UPDATE ON tickets
BEGIN
    SELECT RAISE(ABORT, 'sandbox tickets are append-only');
END;

CREATE TRIGGER IF NOT EXISTS tickets_no_delete
BEFORE DELETE ON tickets
BEGIN
    SELECT RAISE(ABORT, 'sandbox tickets are append-only');
END;
"""


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


@dataclass(frozen=True)
class SandboxSettings:
    db_path: Path = DEFAULT_SANDBOX_DB
    token: str = DEFAULT_SANDBOX_TOKEN
    max_body_bytes: int = 64 * 1024
    local_trust_mode: str = "demo"
    gateway_proof_key: str = ""

    @classmethod
    def from_env(cls) -> SandboxSettings:
        raw_path = os.getenv("SANDBOX_DB_PATH", "").strip()
        path = Path(raw_path) if raw_path else DEFAULT_SANDBOX_DB
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        return cls(
            db_path=path,
            token=os.getenv("SANDBOX_TOKEN", DEFAULT_SANDBOX_TOKEN).strip()
            or DEFAULT_SANDBOX_TOKEN,
            max_body_bytes=int(os.getenv("SANDBOX_MAX_BODY_BYTES", str(64 * 1024))),
            local_trust_mode=os.getenv("LOCAL_TRUST_MODE", "demo").strip().lower() or "demo",
            gateway_proof_key=os.getenv("GATEWAY_PROOF_KEY", "").strip(),
        )

    def validate_local_trust(self) -> None:
        if self.local_trust_mode not in {"demo", "restricted"}:
            raise ValueError("invalid LOCAL_TRUST_MODE")
        if self.local_trust_mode == "restricted" and (
            len(self.token) < 24 or self.token == DEFAULT_SANDBOX_TOKEN
            or len(self.gateway_proof_key) < 24 or self.gateway_proof_key == self.token
        ):
            raise ValueError("restricted sandbox requires distinct non-demo secrets")


class TicketCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    idempotency_key: str = Field(min_length=4, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
    category: Category
    summary: str = Field(min_length=1, max_length=120)
    draft: str = Field(min_length=1, max_length=2000)
    source_inquiry_id: str = Field(min_length=1, max_length=80)


class SandboxDB:
    def __init__(self, path: Path) -> None:
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        conn = self.connect()
        try:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.executescript(SCHEMA)
        finally:
            conn.close()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 30000")
        return conn

    @staticmethod
    def row_dict(row: sqlite3.Row) -> dict:
        return {
            "ticket_id": row["ticket_id"],
            "idempotency_key": row["idempotency_key"],
            "category": row["category"],
            "summary": row["summary"],
            "draft": row["draft"],
            "source_inquiry_id": row["source_inquiry_id"],
            "status": row["status"],
            "synthetic": bool(row["synthetic"]),
            "created_at": row["created_at"],
        }


def create_app(settings: SandboxSettings | None = None) -> FastAPI:
    cfg = settings or SandboxSettings.from_env()
    cfg.validate_local_trust()
    db = SandboxDB(cfg.db_path)
    app = FastAPI(title="Customer Inquiry Sandbox Ticket API", version="0.1.0")

    def require_token(x_sandbox_token: str | None = Header(default=None)) -> None:
        if not x_sandbox_token or not hmac.compare_digest(x_sandbox_token, cfg.token):
            raise SandboxAuthError()

    async def require_gateway_proof(
        request: Request,
        x_request_id: str | None = Header(default=None),
        x_gateway_timestamp: str | None = Header(default=None),
        x_gateway_proof: str | None = Header(default=None),
    ) -> None:
        if cfg.local_trust_mode == "restricted" and not verify_gateway_request(
            cfg.gateway_proof_key, x_gateway_timestamp, x_request_id, await request.body(), x_gateway_proof
        ):
            raise SandboxAuthError()

    class SandboxAuthError(Exception):
        pass

    @app.exception_handler(SandboxAuthError)
    async def auth_error_handler(_request: Request, _exc: SandboxAuthError) -> JSONResponse:
        return JSONResponse(
            status_code=401,
            content={"detail": {"code": "UNAUTHORIZED_SANDBOX", "message": "샌드박스 토큰이 필요합니다."}},
        )

    @app.exception_handler(sqlite3.Error)
    async def db_error_handler(_request: Request, _exc: sqlite3.Error) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"detail": {"code": "SANDBOX_DB_ERROR", "message": "샌드박스 저장소 오류"}},
        )

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok", "service": "sandbox-ticket-api", "synthetic_only": True}

    @app.post("/tickets", dependencies=[Depends(require_token), Depends(require_gateway_proof)])
    async def create_ticket(
        request: Request,
        body: TicketCreate,
        x_request_id: str | None = Header(default=None),
    ) -> JSONResponse:
        raw_body = await request.body()
        if len(raw_body) > cfg.max_body_bytes:
            return JSONResponse(
                status_code=413,
                content={"detail": {"code": "BODY_TOO_LARGE", "message": "요청 본문이 너무 큽니다."}},
            )
        request_id = x_request_id or uuid.uuid4().hex
        conn = db.connect()
        try:
            conn.execute(
                """
                INSERT INTO ticket_post_attempts
                    (request_id, idempotency_key, source_inquiry_id, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (request_id, body.idempotency_key, body.source_inquiry_id, utc_now()),
            )
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute(
                "SELECT * FROM tickets WHERE idempotency_key = ?", (body.idempotency_key,)
            ).fetchone()
            if existing is not None:
                conn.execute("COMMIT")
                ticket = db.row_dict(existing)
                ticket["duplicate"] = True
                return JSONResponse(
                    status_code=200,
                    content={**ticket, "request_id": request_id},
                    headers={"X-Request-Id": request_id},
                )
            ticket_id = "TKT-" + uuid.uuid4().hex[:12].upper()
            created_at = utc_now()
            conn.execute(
                """
                INSERT INTO tickets (ticket_id, idempotency_key, category, summary, draft,
                                     source_inquiry_id, status, synthetic, created_at)
                VALUES (?, ?, ?, ?, ?, ?, 'OPEN', 1, ?)
                """,
                (
                    ticket_id,
                    body.idempotency_key,
                    body.category,
                    body.summary,
                    body.draft,
                    body.source_inquiry_id,
                    created_at,
                ),
            )
            conn.execute("COMMIT")
            row = conn.execute("SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)).fetchone()
            ticket = db.row_dict(row)
            ticket["duplicate"] = False
            return JSONResponse(
                status_code=201,
                content={**ticket, "request_id": request_id},
                headers={"X-Request-Id": request_id},
            )
        except BaseException:
            with contextlib.suppress(sqlite3.Error):
                conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    @app.get("/tickets/by-key/{idempotency_key}", dependencies=[Depends(require_token)])
    def get_ticket_by_key(idempotency_key: str) -> JSONResponse:
        conn = db.connect()
        try:
            row = conn.execute(
                "SELECT * FROM tickets WHERE idempotency_key = ?", (idempotency_key,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return JSONResponse(
                status_code=404,
                content={"detail": {"code": "TICKET_NOT_FOUND", "message": "티켓이 없습니다."}},
            )
        ticket = db.row_dict(row)
        ticket["duplicate"] = False
        return JSONResponse(status_code=200, content=ticket)

    @app.get("/tickets/{ticket_id}", dependencies=[Depends(require_token)])
    def get_ticket(ticket_id: str) -> JSONResponse:
        conn = db.connect()
        try:
            row = conn.execute(
                "SELECT * FROM tickets WHERE ticket_id = ?", (ticket_id,)
            ).fetchone()
        finally:
            conn.close()
        if row is None:
            return JSONResponse(
                status_code=404,
                content={"detail": {"code": "TICKET_NOT_FOUND", "message": "티켓이 없습니다."}},
            )
        return JSONResponse(status_code=200, content=db.row_dict(row))

    return app
