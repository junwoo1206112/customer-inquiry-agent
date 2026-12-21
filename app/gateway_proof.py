"""Content-bound proof for restricted local gateway-to-sandbox writes."""

from __future__ import annotations

import hashlib
import hmac
import time


def sign_gateway_request(key: str, timestamp: str, request_id: str, body: bytes) -> str:
    message = timestamp.encode("ascii") + b"\n" + request_id.encode("ascii") + b"\n" + body
    return hmac.new(key.encode("utf-8"), message, hashlib.sha256).hexdigest()


def verify_gateway_request(
    key: str, timestamp: str | None, request_id: str | None, body: bytes,
    signature: str | None, *, now: float | None = None,
) -> bool:
    if not timestamp or not request_id or not signature or len(request_id) > 128 or len(signature) != 64:
        return False
    try:
        when = int(timestamp)
    except ValueError:
        return False
    current = time.time() if now is None else now
    if abs(current - when) > 60:
        return False
    if any(ord(char) > 127 or char in "\r\n" for char in request_id):
        return False
    expected = sign_gateway_request(key, timestamp, request_id, body)
    return hmac.compare_digest(signature, expected)
