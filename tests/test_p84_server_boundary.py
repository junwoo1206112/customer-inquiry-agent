"""Exact allowlist parsing and conservative temporal matching for Ollama logs."""

from __future__ import annotations

import json
from datetime import timedelta, timezone

from scripts.diagnose_p84_server_boundary import (
    _log_cursor,
    correlate_single,
    parse_go_duration_ms,
    parse_safe_gin_chat,
    safe_records_after,
)

ZONE = timezone(timedelta(hours=9))
SAFE = '[GIN] 2026/12/21 - 21:13:42 | 500 | 2m0s | 127.0.0.1 | POST "/api/chat"'


def test_exact_chat_completion_allowlist_and_duration():
    assert parse_go_duration_ms("2m0s") == 120000.0
    assert parse_go_duration_ms("12.99s") == 12990.0
    assert parse_go_duration_ms("1.5ms") == 1.5
    parsed = parse_safe_gin_chat(SAFE, ZONE)
    assert parsed == {
        "server_handler_end_utc": "2026-12-21T12:13:42Z",
        "server_http_status": 500,
        "server_handler_ms": 120000.0,
    }
    for unsafe in (
        SAFE + " PRIVATE_PROMPT",
        SAFE.replace('"/api/chat"', '"/api/generate"'),
        SAFE.replace("POST", "GET"),
        SAFE.replace("2m0s", "SENSITIVE"),
        SAFE.replace("2026/12/21", "2026/99/21"),
    ):
        assert parse_safe_gin_chat(unsafe, ZONE) is None
    assert "127.0.0.1" not in json.dumps(parsed)


def test_log_window_discard_and_rotation_fail_closed(tmp_path):
    path = tmp_path / "server.log"
    path.write_text("old log line\n", encoding="utf-8")
    cursor = _log_cursor(path)
    with path.open("a", encoding="utf-8") as handle:
        handle.write('PRIVATE_PROMPT_AND_OUTPUT\n')
        handle.write(SAFE + "\n")
        handle.write('[GIN] 2026/12/21 - 21:13:43 | 200 | 1s | 127.0.0.1 | GET "/health"\n')
    records, error = safe_records_after(path, cursor, ZONE)
    assert error is None and len(records) == 1
    assert "PRIVATE" not in json.dumps(records)
    path.write_text("", encoding="utf-8")
    assert safe_records_after(path, cursor, ZONE) == ([], "log_rotated_or_truncated")


def test_temporal_match_does_not_claim_request_identity_or_response_start():
    manifest = {
        "started_at": "2026-12-21T12:11:41Z",
        "finished_at": "2026-12-21T12:13:43Z",
    }
    record = parse_safe_gin_chat(SAFE, ZONE)
    match = correlate_single(record, manifest)
    assert match["association"] == "single_temporal_match_no_request_id"
    assert match["server"]["server_handler_start_estimate_utc"] == "2026-12-21T12:11:42Z"
    assert match["server"]["server_response_start_utc"] is None
    assert correlate_single(record, {"started_at": "2026-12-21T11:00:00Z",
                                     "finished_at": "2026-12-21T11:01:00Z"})["association"] == "time_window_mismatch"
