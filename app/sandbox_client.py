"""HTTP client for the separate loopback sandbox ticket service."""

from __future__ import annotations

import json
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

import httpx

from app.config import Settings
from app.gateway_proof import sign_gateway_request
from app.safe_http import SafeHttpError, base_port, validate_loopback_url


@dataclass
class SandboxCallResult:
    outcome: str  # success | failed | ambiguous
    status_code: int | None = None
    body: dict[str, Any] | None = None
    error_code: str | None = None
    error_detail: str | None = None
    attempts: int = 0
    request_id: str = ""
    duplicate: bool = False
    ticket_id: str | None = None
    http_statuses: list[int] = field(default_factory=list)


class SandboxClient:
    def __init__(self, settings: Settings) -> None:
        self.base_url = settings.sandbox_url.rstrip("/")
        self.token = settings.sandbox_token
        self.timeout = settings.sandbox_timeout_seconds
        self.max_retries = max(0, settings.sandbox_max_retries)
        self.backoff = max(0.0, settings.sandbox_retry_backoff_seconds)
        self.max_bytes = settings.max_http_response_bytes
        self.gateway_proof_key = settings.gateway_proof_key if settings.local_trust_mode == "restricted" else ""
        self._expected_port = base_port(self.base_url)

    def _validate(self) -> str:
        target = validate_loopback_url(self.base_url, expected_port=self._expected_port)
        return target.normalized_base

    def _request_once(
        self,
        method: str,
        path: str,
        *,
        request_id: str,
        json_body: dict[str, Any] | None = None,
    ) -> tuple[str, int | None, dict[str, Any] | None, str | None, str | None]:
        headers = {
            "X-Sandbox-Token": self.token,
            "X-Request-Id": request_id,
            "Accept": "application/json",
        }
        content: bytes | None = None
        if method == "POST" and self.gateway_proof_key and json_body is not None:
            content = json.dumps(json_body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
            timestamp = str(int(time.time()))
            headers.update({
                "Content-Type": "application/json",
                "X-Gateway-Timestamp": timestamp,
                "X-Gateway-Proof": sign_gateway_request(self.gateway_proof_key, timestamp, request_id, content),
            })
        try:
            base = self._validate()
            url = base + path
            with httpx.Client(
                trust_env=False,
                follow_redirects=False,
                timeout=self.timeout,
            ) as client, client.stream(method, url, headers=headers, json=json_body if content is None else None,
                                       content=content) as response:
                status = response.status_code
                if 300 <= status < 400:
                    return "failed", status, None, "REDIRECT_BLOCKED", "리다이렉트는 허용하지 않습니다."
                chunks: list[bytes] = []
                total = 0
                for chunk in response.iter_bytes():
                    total += len(chunk)
                    if total > self.max_bytes:
                        return "ambiguous", status, None, "RESPONSE_TOO_LARGE", "샌드박스 응답 크기 제한 초과"
                    chunks.append(chunk)
                raw = b"".join(chunks)
                body: dict[str, Any] | None = None
                if raw:
                    try:
                        parsed = json.loads(raw.decode("utf-8"))
                        if isinstance(parsed, dict):
                            body = parsed
                    except (UnicodeDecodeError, json.JSONDecodeError):
                        body = None
                if status in {200, 201} and body is not None and body.get("ticket_id"):
                    return "success", status, body, None, None
                if status == 404:
                    return "not_found", status, body, "NOT_FOUND", "티켓을 찾을 수 없습니다."
                if status == 429:
                    return "retry", status, body, "SANDBOX_429", "샌드박스 요청 제한"
                if 500 <= status < 600:
                    return "retry", status, body, "SANDBOX_5XX", "샌드박스 서버 오류"
                if 400 <= status < 500:
                    return "failed", status, body, "SANDBOX_4XX", "샌드박스 요청 거절"
                return "ambiguous", status, body, "SANDBOX_UNEXPECTED", "예상치 못한 샌드박스 응답"
        except SafeHttpError as exc:
            return "failed", None, None, exc.code, exc.message
        except httpx.TimeoutException:
            return "retry", None, None, "SANDBOX_TIMEOUT", "샌드박스 응답 시간 초과"
        except httpx.HTTPError as exc:
            return "retry", None, None, "SANDBOX_TRANSPORT", f"샌드박스 전송 오류: {type(exc).__name__}"

    def create_ticket(
        self,
        payload: dict[str, Any],
        *,
        request_id: str | None = None,
        sleep_fn=time.sleep,
    ) -> SandboxCallResult:
        request_id = request_id or uuid.uuid4().hex
        result = SandboxCallResult(outcome="ambiguous", request_id=request_id)
        total_attempts = self.max_retries + 1
        for attempt in range(1, total_attempts + 1):
            outcome, status, body, error_code, error_detail = self._request_once(
                "POST", "/tickets", request_id=request_id, json_body=payload
            )
            result.attempts = attempt
            result.status_code = status
            result.body = body
            result.error_code = error_code
            result.error_detail = error_detail
            if status is not None:
                result.http_statuses.append(status)
            if outcome == "success":
                result.outcome = "success"
                result.ticket_id = str(body.get("ticket_id")) if body else None
                result.duplicate = bool(body.get("duplicate")) if body else False
                return result
            if outcome == "failed":
                result.outcome = "failed"
                return result
            if outcome == "retry":
                if attempt < total_attempts:
                    if self.backoff:
                        sleep_fn(self.backoff * attempt)
                    continue
                # Exhausted retries: 5xx/timeout/transport are ambiguous; 429 after cap is failed.
                if error_code == "SANDBOX_429":
                    result.outcome = "failed"
                else:
                    result.outcome = "ambiguous"
                return result
            result.outcome = "ambiguous"
            return result
        return result

    def get_ticket(self, ticket_id: str, *, request_id: str | None = None) -> SandboxCallResult:
        request_id = request_id or uuid.uuid4().hex
        outcome, status, body, error_code, error_detail = self._request_once(
            "GET", f"/tickets/{ticket_id}", request_id=request_id
        )
        result = SandboxCallResult(
            outcome="success" if outcome == "success" else ("failed" if outcome == "not_found" else "failed"),
            status_code=status,
            body=body,
            error_code=error_code,
            error_detail=error_detail,
            attempts=1,
            request_id=request_id,
            ticket_id=str(body.get("ticket_id")) if body and body.get("ticket_id") else None,
            http_statuses=[status] if status is not None else [],
        )
        if outcome == "retry":
            result.outcome = "ambiguous"
        return result

    def get_by_key(self, idempotency_key: str, *, request_id: str | None = None) -> SandboxCallResult:
        request_id = request_id or uuid.uuid4().hex
        outcome, status, body, error_code, error_detail = self._request_once(
            "GET", f"/tickets/by-key/{idempotency_key}", request_id=request_id
        )
        if outcome == "success":
            result_outcome = "success"
        elif outcome == "not_found":
            result_outcome = "not_found"
        elif outcome in {"retry"}:
            result_outcome = "ambiguous"
        else:
            result_outcome = "failed"
        return SandboxCallResult(
            outcome=result_outcome,
            status_code=status,
            body=body,
            error_code=error_code,
            error_detail=error_detail,
            attempts=1,
            request_id=request_id,
            ticket_id=str(body.get("ticket_id")) if body and body.get("ticket_id") else None,
            http_statuses=[status] if status is not None else [],
        )
