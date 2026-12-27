"""Environment-driven settings for the gateway."""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "customer_inquiry.db"
DEFAULT_CORPUS_DIR = PROJECT_ROOT / "fixtures" / "corpus"
DEFAULT_DATASET_DIR = PROJECT_ROOT / "fixtures" / "datasets"
DEFAULT_EVIDENCE_DIR = PROJECT_ROOT / "evidence"
DEFAULT_FIXTURE_RESPONSES = PROJECT_ROOT / "fixtures" / "fixture_model_responses.json"

DEFAULT_EVIDENCE_CONTRACT = PROJECT_ROOT / "fixtures" / "evidence_contract.json"

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_OLLAMA_MODEL = "qwen2.5:3b"
DEFAULT_SANDBOX_URL = "http://127.0.0.1:8090"
DEFAULT_PROMPT_VERSION = "prompt-v7"
DEFAULT_REVIEWER_ID = "demo-reviewer"
DEFAULT_REVIEWER_TOKEN = "local-reviewer-token"
DEFAULT_SANDBOX_TOKEN = "local-sandbox-token"


def _env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    return default if raw is None else raw.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _env_path(name: str, default: Path) -> Path:
    raw = os.getenv(name)
    if raw is None or not raw.strip():
        return default
    path = Path(raw).expanduser()
    return path if path.is_absolute() else (PROJECT_ROOT / path)


@dataclass(frozen=True)
class Settings:
    db_path: Path = DEFAULT_DB_PATH
    corpus_dir: Path = DEFAULT_CORPUS_DIR
    evidence_contract_path: Path = DEFAULT_EVIDENCE_CONTRACT
    dataset_dir: Path = DEFAULT_DATASET_DIR
    evidence_dir: Path = DEFAULT_EVIDENCE_DIR
    fixture_responses_path: Path = DEFAULT_FIXTURE_RESPONSES
    model_provider: str = "ollama"
    ollama_url: str = DEFAULT_OLLAMA_URL
    ollama_model: str = DEFAULT_OLLAMA_MODEL
    model_timeout_seconds: float = 120.0
    model_multi_read_timeout_seconds: float | None = None
    model_phase_diagnostics: bool = False
    model_http_boundary_diagnostics: bool = False
    model_seed: int = 42
    prompt_version: str = DEFAULT_PROMPT_VERSION
    model_action_retry: bool = False
    model_grounded_draft: bool = False
    model_structured_output: bool = False
    focused_retrieval: bool = False
    model_per_question: bool = False
    model_per_question_action_retry: bool = False
    model_component_repair: bool = True
    model_quote_draft: bool = False
    model_supported_status_guidance: bool = False
    model_unsupported_category_hold: bool = False
    restricted_evidence_contract: bool = True
    model_component_citation_diagnostics: bool = False
    model_component_full_quote_diagnostics: bool = False
    model_retry_timeout_seconds: float = 15.0
    sandbox_url: str = DEFAULT_SANDBOX_URL
    sandbox_token: str = DEFAULT_SANDBOX_TOKEN
    sandbox_timeout_seconds: float = 5.0
    sandbox_max_retries: int = 2
    sandbox_retry_backoff_seconds: float = 0.05
    reviewer_id: str = DEFAULT_REVIEWER_ID
    reviewer_token: str = DEFAULT_REVIEWER_TOKEN
    session_secret: str = field(default_factory=lambda: secrets.token_hex(32))
    local_trust_mode: str = "demo"
    gateway_proof_key: str = ""
    max_inquiry_chars: int = 4000
    max_http_response_bytes: int = 128 * 1024
    max_retrieval_hits: int = 3
    model_device: str = "CPU/GPU local host"

    @classmethod
    def from_env(cls) -> Settings:
        if os.getenv("LOCAL_TRUST_MODE", "demo").strip().lower() == "restricted" and not os.getenv("SESSION_SECRET", "").strip():
            raise ValueError("restricted local mode requires explicit SESSION_SECRET")
        secret = os.getenv("SESSION_SECRET", "").strip() or secrets.token_hex(32)
        multi_read_seconds = _env_float("MODEL_MULTI_READ_TIMEOUT_SECONDS", 0.0)
        return cls(
            db_path=_env_path("INQUIRY_DB_PATH", DEFAULT_DB_PATH),
            corpus_dir=_env_path("CORPUS_DIR", DEFAULT_CORPUS_DIR),
            evidence_contract_path=_env_path("EVIDENCE_CONTRACT_PATH", DEFAULT_EVIDENCE_CONTRACT),
            dataset_dir=_env_path("DATASET_DIR", DEFAULT_DATASET_DIR),
            evidence_dir=_env_path("EVIDENCE_DIR", DEFAULT_EVIDENCE_DIR),
            fixture_responses_path=_env_path(
                "FIXTURE_RESPONSES_PATH", DEFAULT_FIXTURE_RESPONSES
            ),
            model_provider=os.getenv("MODEL_PROVIDER", "ollama").strip().lower() or "ollama",
            ollama_url=os.getenv("OLLAMA_URL", DEFAULT_OLLAMA_URL).strip() or DEFAULT_OLLAMA_URL,
            ollama_model=os.getenv("OLLAMA_MODEL", DEFAULT_OLLAMA_MODEL).strip()
            or DEFAULT_OLLAMA_MODEL,
            model_timeout_seconds=_env_float("MODEL_TIMEOUT_SECONDS", 120.0),
            model_multi_read_timeout_seconds=multi_read_seconds if 0 < multi_read_seconds <= 120 else None,
            model_phase_diagnostics=_env_bool("MODEL_PHASE_DIAGNOSTICS"),
            model_http_boundary_diagnostics=_env_bool("MODEL_HTTP_BOUNDARY_DIAGNOSTICS"),
            model_seed=_env_int("MODEL_SEED", 42),
            prompt_version=os.getenv("PROMPT_VERSION", DEFAULT_PROMPT_VERSION).strip()
            or DEFAULT_PROMPT_VERSION,
            model_action_retry=_env_bool("MODEL_ACTION_RETRY"),
            model_grounded_draft=_env_bool("MODEL_GROUNDED_DRAFT"),
            model_structured_output=_env_bool("MODEL_STRUCTURED_OUTPUT"),
            focused_retrieval=_env_bool("FOCUSED_RETRIEVAL"),
            model_per_question=_env_bool("MODEL_PER_QUESTION"),
            model_per_question_action_retry=_env_bool("MODEL_PER_QUESTION_ACTION_RETRY"),
            model_component_repair=_env_bool("MODEL_COMPONENT_REPAIR", True),
            model_quote_draft=_env_bool("MODEL_QUOTE_DRAFT"),
            model_supported_status_guidance=_env_bool("MODEL_SUPPORTED_STATUS_GUIDANCE"),
            model_unsupported_category_hold=_env_bool("MODEL_UNSUPPORTED_CATEGORY_HOLD"),
            restricted_evidence_contract=_env_bool("RESTRICTED_EVIDENCE_CONTRACT", True),
            model_component_citation_diagnostics=_env_bool("MODEL_COMPONENT_CITATION_DIAGNOSTICS"),
            model_component_full_quote_diagnostics=_env_bool("MODEL_COMPONENT_FULL_QUOTE_DIAGNOSTICS"),
            model_retry_timeout_seconds=min(15.0, max(0.1, _env_float("MODEL_RETRY_TIMEOUT_SECONDS", 15.0))),
            sandbox_url=os.getenv("SANDBOX_URL", DEFAULT_SANDBOX_URL).strip() or DEFAULT_SANDBOX_URL,
            sandbox_token=os.getenv("SANDBOX_TOKEN", DEFAULT_SANDBOX_TOKEN).strip()
            or DEFAULT_SANDBOX_TOKEN,
            sandbox_timeout_seconds=_env_float("SANDBOX_TIMEOUT_SECONDS", 5.0),
            sandbox_max_retries=_env_int("SANDBOX_MAX_RETRIES", 2),
            sandbox_retry_backoff_seconds=_env_float("SANDBOX_RETRY_BACKOFF_SECONDS", 0.05),
            reviewer_id=os.getenv("REVIEWER_ID", DEFAULT_REVIEWER_ID).strip()
            or DEFAULT_REVIEWER_ID,
            reviewer_token=os.getenv("REVIEWER_TOKEN", DEFAULT_REVIEWER_TOKEN).strip()
            or DEFAULT_REVIEWER_TOKEN,
            session_secret=secret,
            local_trust_mode=os.getenv("LOCAL_TRUST_MODE", "demo").strip().lower() or "demo",
            gateway_proof_key=os.getenv("GATEWAY_PROOF_KEY", "").strip(),
            max_inquiry_chars=_env_int("MAX_INQUIRY_CHARS", 4000),
            max_http_response_bytes=_env_int("MAX_HTTP_RESPONSE_BYTES", 128 * 1024),
            max_retrieval_hits=_env_int("MAX_RETRIEVAL_HITS", 3),
            model_device=os.getenv("MODEL_DEVICE", "CPU/GPU local host").strip()
            or "CPU/GPU local host",
        )

    def ensure_dirs(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.evidence_dir.mkdir(parents=True, exist_ok=True)

    def validate_local_trust(self) -> None:
        if self.local_trust_mode not in {"demo", "restricted"}:
            raise ValueError("invalid LOCAL_TRUST_MODE")
        if self.local_trust_mode != "restricted":
            return
        secrets_to_check = (self.reviewer_token, self.sandbox_token, self.session_secret, self.gateway_proof_key)
        if (any(len(value) < 24 for value in secrets_to_check)
                or len(set(secrets_to_check)) != len(secrets_to_check)
                or self.reviewer_token == DEFAULT_REVIEWER_TOKEN
                or self.sandbox_token == DEFAULT_SANDBOX_TOKEN
                or self.session_secret in {"local-compose-session-secret-change-me",
                                           "replace-with-a-long-random-local-secret"}):
            raise ValueError("restricted local mode requires distinct non-demo secrets of at least 24 characters")
