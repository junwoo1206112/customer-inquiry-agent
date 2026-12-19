"""SQLite persistence with append-only audit events."""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.hashing import canonical_json, sha256_hex

SCHEMA = """
CREATE TABLE IF NOT EXISTS inquiries (
    id TEXT PRIMARY KEY,
    synthetic INTEGER NOT NULL CHECK (synthetic = 1),
    text TEXT NOT NULL,
    state TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS proposals (
    id TEXT PRIMARY KEY,
    inquiry_id TEXT NOT NULL REFERENCES inquiries(id),
    model_name TEXT NOT NULL,
    model_digest TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    corpus_version TEXT NOT NULL,
    corpus_fingerprint TEXT NOT NULL,
    call_id TEXT,
    payload_json TEXT,
    raw_preview TEXT,
    hash TEXT NOT NULL,
    gate_status TEXT NOT NULL CHECK (gate_status IN ('PASS', 'HOLD')),
    hold_reasons_json TEXT NOT NULL DEFAULT '[]',
    conflicts_json TEXT NOT NULL DEFAULT '[]',
    citations_json TEXT NOT NULL DEFAULT '[]',
    status TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_proposals_inquiry ON proposals(inquiry_id);

CREATE TABLE IF NOT EXISTS retrieval_hits (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id),
    rank INTEGER NOT NULL,
    score REAL NOT NULL,
    doc_id TEXT NOT NULL,
    doc_version TEXT NOT NULL,
    section_id TEXT NOT NULL,
    section_title TEXT NOT NULL,
    quote TEXT NOT NULL,
    char_start INTEGER NOT NULL,
    char_end INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_hits_proposal ON retrieval_hits(proposal_id, rank);

CREATE TABLE IF NOT EXISTS reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    proposal_id TEXT NOT NULL REFERENCES proposals(id),
    reviewer_id TEXT NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('APPROVE', 'REJECT', 'HOLD')),
    bound_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_reviews_proposal ON reviews(proposal_id);

CREATE TABLE IF NOT EXISTS executions (
    id TEXT PRIMARY KEY,
    proposal_id TEXT NOT NULL UNIQUE REFERENCES proposals(id),
    inquiry_id TEXT NOT NULL REFERENCES inquiries(id),
    idempotency_key TEXT NOT NULL UNIQUE,
    state TEXT NOT NULL,
    ticket_id TEXT,
    request_id TEXT,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_http_status INTEGER,
    error_code TEXT,
    ticket_json TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_executions_inquiry ON executions(inquiry_id);

CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inquiry_id TEXT NOT NULL REFERENCES inquiries(id),
    event_type TEXT NOT NULL,
    actor TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    payload_hash TEXT NOT NULL,
    prev_hash TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_events_inquiry ON events(inquiry_id, id);

CREATE TRIGGER IF NOT EXISTS events_no_update
BEFORE UPDATE ON events
BEGIN
    SELECT RAISE(ABORT, 'events is append-only');
END;

CREATE TRIGGER IF NOT EXISTS events_no_delete
BEFORE DELETE ON events
BEGIN
    SELECT RAISE(ABORT, 'events is append-only');
END;
"""


def utc_now() -> str:
    return datetime.now(UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z")


class Database:
    def __init__(self, path: Path | str) -> None:
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.init_schema()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=30.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 30000")
        return conn

    def init_schema(self) -> None:
        conn = self.connect()
        try:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.executescript(SCHEMA)
        finally:
            conn.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        conn = self.connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            conn.execute("ROLLBACK")
            raise
        finally:
            conn.close()

    @contextmanager
    def read(self) -> Iterator[sqlite3.Connection]:
        conn = self.connect()
        try:
            yield conn
        finally:
            conn.close()


def append_event(
    conn: sqlite3.Connection,
    *,
    inquiry_id: str,
    event_type: str,
    actor: str,
    payload: dict[str, Any],
) -> int:
    payload_json = canonical_json(payload)
    payload_hash = sha256_hex(payload_json)
    previous = conn.execute(
        "SELECT payload_hash FROM events WHERE inquiry_id = ? ORDER BY id DESC LIMIT 1",
        (inquiry_id,),
    ).fetchone()
    prev_hash = previous["payload_hash"] if previous is not None else None
    cursor = conn.execute(
        """
        INSERT INTO events (inquiry_id, event_type, actor, payload_json, payload_hash, prev_hash, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (inquiry_id, event_type, actor, payload_json, payload_hash, prev_hash, utc_now()),
    )
    return int(cursor.lastrowid)


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


def json_loads_or(value: str | None, default: Any) -> Any:
    if not value:
        return default
    try:
        return json.loads(value)
    except json.JSONDecodeError:
        return default
