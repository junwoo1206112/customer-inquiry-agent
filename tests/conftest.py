from __future__ import annotations

import shutil
import socket
import threading
import time
from pathlib import Path
from typing import Any

import httpx
import pytest
import uvicorn

from app.config import Settings
from app.corpus import load_corpus
from sandbox_app.main import SandboxSettings
from sandbox_app.main import create_app as create_sandbox_app

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CORPUS_SRC = PROJECT_ROOT / "fixtures" / "corpus"
DATASET_DIR = PROJECT_ROOT / "fixtures" / "datasets"
FIXTURE_RESPONSES = PROJECT_ROOT / "fixtures" / "fixture_model_responses.json"

REVIEWER_TOKEN = "test-reviewer-token"
SANDBOX_TOKEN = "test-sandbox-token"


def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@pytest.fixture
def corpus_copy(tmp_path: Path) -> Path:
    target = tmp_path / "corpus"
    shutil.copytree(CORPUS_SRC, target)
    return target


def make_settings(tmp_path: Path, corpus_dir: Path, **overrides: Any) -> Settings:
    defaults: dict[str, Any] = {
        "db_path": tmp_path / "app.db",
        "corpus_dir": corpus_dir,
        "dataset_dir": DATASET_DIR,
        "evidence_dir": tmp_path / "evidence",
        "fixture_responses_path": FIXTURE_RESPONSES,
        "model_provider": "fixture",
        "model_timeout_seconds": 2.0,
        "sandbox_url": "http://127.0.0.1:8090",
        "sandbox_token": SANDBOX_TOKEN,
        "sandbox_timeout_seconds": 1.0,
        "sandbox_max_retries": 2,
        "sandbox_retry_backoff_seconds": 0.0,
        "reviewer_id": "test-reviewer",
        "reviewer_token": REVIEWER_TOKEN,
        "session_secret": "test-session-secret",
        "max_retrieval_hits": 3,
        # P15: the product default is contract-on; the shared test helper keeps
        # legacy tests on the pre-promotion behavior, contract tests opt in.
        "restricted_evidence_contract": False,
    }
    defaults.update(overrides)
    return Settings(**defaults)


class UvicornThread:
    def __init__(self, app, port: int) -> None:
        config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error", lifespan="off")
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, daemon=True)
        self.port = port
        self.url = f"http://127.0.0.1:{port}"

    def start(self, health_path: str = "/health") -> None:
        self.thread.start()
        deadline = time.time() + 10
        while time.time() < deadline:
            if not self.thread.is_alive():
                raise RuntimeError("uvicorn thread exited early")
            try:
                response = httpx.get(self.url + health_path, timeout=0.5, trust_env=False)
                if response.status_code == 200:
                    return
            except httpx.HTTPError:
                time.sleep(0.05)
        raise RuntimeError("uvicorn thread did not become healthy")

    def stop(self) -> None:
        self.server.should_exit = True
        self.thread.join(timeout=5)


@pytest.fixture
def sandbox_server(tmp_path: Path):
    port = free_port()
    db_path = tmp_path / "sandbox.db"
    app = create_sandbox_app(SandboxSettings(db_path=db_path, token=SANDBOX_TOKEN))
    server = UvicornThread(app, port)
    server.start()
    try:
        yield {"url": server.url, "port": port, "token": SANDBOX_TOKEN, "db_path": db_path}
    finally:
        server.stop()


class SpySandbox:
    def __init__(self) -> None:
        self.create_calls: list[dict[str, Any]] = []
        self.get_calls: list[str] = []
        self.by_key_calls: list[str] = []
        self.tickets: dict[str, dict[str, Any]] = {}

    def create_ticket(self, payload: dict[str, Any], *, request_id: str | None = None):
        from app.sandbox_client import SandboxCallResult

        self.create_calls.append(payload)
        ticket = {
            "ticket_id": "TKT-SPY",
            "idempotency_key": payload["idempotency_key"],
            "category": payload["category"],
            "summary": payload["summary"],
            "draft": payload["draft"],
            "source_inquiry_id": payload["source_inquiry_id"],
            "status": "OPEN",
            "synthetic": True,
            "created_at": "2026-12-15T00:00:00.000Z",
        }
        self.tickets[ticket["ticket_id"]] = ticket
        return SandboxCallResult(
            outcome="success",
            status_code=201,
            body=ticket.copy(),
            attempts=1,
            request_id=request_id or "spy",
            ticket_id="TKT-SPY",
        )

    def get_ticket(self, ticket_id: str, *, request_id: str | None = None):
        from app.sandbox_client import SandboxCallResult

        self.get_calls.append(ticket_id)
        ticket = self.tickets[ticket_id]
        return SandboxCallResult(outcome="success", status_code=200, body=ticket.copy(), attempts=1, ticket_id=ticket_id)

    def get_by_key(self, idempotency_key: str, *, request_id: str | None = None):
        from app.sandbox_client import SandboxCallResult

        self.by_key_calls.append(idempotency_key)
        return SandboxCallResult(outcome="not_found", status_code=404, attempts=1)


def valid_response(
    doc_id: str,
    section_id: str,
    *,
    category: str = "shipping",
    question_text: str = "질문",
    ticket: bool = True,
    quote: str | None = None,
    ref: str | None = None,
) -> dict[str, Any]:
    corpus = load_corpus(CORPUS_SRC)
    section = corpus.get_section(doc_id, section_id)
    assert section is not None, f"missing section {doc_id}/{section_id}"
    quote_text = quote if quote is not None else section.text.split(".")[0] + "."
    if ref is None:
        hits = corpus.search(question_text, top_k=3)
        ref = next(
            (f"D{hit.rank}" for hit in hits if hit.doc_id == doc_id and hit.section_id == section_id),
            "D1",
        )
    draft = f"{section.title} 안내: {quote_text}"
    response: dict[str, Any] = {
        "category": category,
        "questions": [
            {
                "index": 0,
                "text": question_text,
                "status": "SUPPORTED",
                "citation_ids": ["c1"],
            }
        ],
        "citations": [
            {
                "id": "c1",
                "ref": ref,
                "quote": quote_text,
            }
        ],
        "draft": draft,
        "ticket_action": {
            "command": "create_ticket",
            "category": category,
            "summary": f"{section.title} 문의",
        }
        if ticket
        else None,
    }
    return response
