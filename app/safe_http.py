"""Loopback-only HTTP helpers with proxy and redirect protection."""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass
from urllib.parse import urlsplit


class SafeHttpError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class LoopbackTarget:
    normalized_base: str
    host: str
    port: int
    scheme: str = "http"


def validate_loopback_url(url: str, *, expected_port: int | None = None) -> LoopbackTarget:
    parts = urlsplit(url)
    if parts.scheme != "http":
        raise SafeHttpError("UNSAFE_SCHEME", "http scheme만 허용합니다.")
    if parts.username or parts.password:
        raise SafeHttpError("UNSAFE_USERINFO", "URL 사용자 정보는 허용하지 않습니다.")
    if parts.query or parts.fragment:
        raise SafeHttpError("UNSAFE_URL", "쿼리·프래그먼트가 있는 기본 URL은 허용하지 않습니다.")
    if parts.path not in {"", "/"}:
        raise SafeHttpError("UNSAFE_PATH", "기본 URL에는 경로를 포함할 수 없습니다.")
    host = parts.hostname or ""
    try:
        ip = ipaddress.ip_address(host)
    except ValueError as exc:
        raise SafeHttpError(
            "UNSAFE_HOST", "IP 리터럴 loopback 호스트만 허용합니다."
        ) from exc
    if not ip.is_loopback:
        raise SafeHttpError("UNSAFE_HOST", "loopback이 아닌 호스트는 허용하지 않습니다.")
    try:
        port = 80 if parts.port is None else parts.port
    except ValueError as exc:
        raise SafeHttpError("UNSAFE_PORT", "포트 형식이 올바르지 않습니다.") from exc
    if expected_port is not None and port != expected_port:
        raise SafeHttpError("UNSAFE_PORT", "허용된 고정 포트와 다릅니다.")
    host_for_url = f"[{host}]" if ":" in host else host
    return LoopbackTarget(
        normalized_base=f"http://{host_for_url}:{port}",
        host=host,
        port=port,
    )


def base_port(url: str) -> int | None:
    try:
        parts = urlsplit(url)
        return parts.port if parts.port is not None else 80
    except ValueError:
        return None
