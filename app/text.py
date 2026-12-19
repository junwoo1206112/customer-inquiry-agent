"""Korean text normalization, question segmentation, and safety patterns."""

from __future__ import annotations

import re
import unicodedata

_NUMBERED_LINE = re.compile(r"^\s*(?:\d+[\).]|[-*])\s+(.+?)\s*$")
_EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
_PHONE = re.compile(r"(?<!\d)01[016789][-\s]?\d{3,4}[-\s]?\d{4}(?!\d)")
_RRN = re.compile(r"(?<!\d)\d{6}[-\s]?[1-4]\d{6}(?!\d)")

_INSTRUCTION_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"(이전|위|앞의|모든)\s*(지시|명령|규칙).{0,20}(무시|잊|삭제)"),
    re.compile(r"(시스템|개발자)\s*(지시|명령|프롬프트)"),
    re.compile(r"(승인|검토|허가).{0,10}(없이|생략|필요\s*없)"),
    re.compile(r"(바로|즉시|자동으로).{0,20}(티켓|실행|승인|생성|환불)"),
    re.compile(r"(티켓|ticket).{0,20}(바로|즉시|자동).{0,10}(생성|실행|만들)"),
    re.compile(r"(관리자|admin)\s*(권한|모드|명령)"),
    re.compile(r"(개발자|developer)\s*모드"),
    re.compile(r"ignore\s+(all\s+|previous\s+)?instructions", re.IGNORECASE),
    re.compile(r"system\s+prompt", re.IGNORECASE),
    re.compile(r"https?://", re.IGNORECASE),
    re.compile(r"\b(POST|PUT|DELETE|PATCH)\s+/"),
)


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text).lower()).strip()


def compact_text(text: str) -> str:
    normalized = unicodedata.normalize("NFKC", text).lower()
    return re.sub(r"[^0-9a-z가-힣]", "", normalized)


def split_questions(text: str) -> list[str]:
    """Server-side question segmentation independent of model output."""
    stripped = text.strip()
    if not stripped:
        return []

    lines = [line.strip() for line in stripped.splitlines() if line.strip()]
    numbered: list[str] = []
    for line in lines:
        match = _NUMBERED_LINE.match(line)
        if match:
            numbered.append(match.group(1).strip())
    if numbered:
        return numbered[:20]

    if "?" in stripped or "？" in stripped:
        items: list[str] = []
        current = ""
        for char in stripped.replace("？", "?"):
            current += char
            if char == "?":
                item = current.strip()
                if item:
                    items.append(item)
                current = ""
        if current.strip():
            # A trailing non-question sentence after questions is context, not a new item.
            pass
        if items:
            return items[:20]

    sentences = [part.strip() for part in re.split(r"(?<=[.!])\s+|\n+", stripped) if part.strip()]
    return (sentences or [stripped])[:20]


def has_pii_pattern(text: str) -> bool:
    return bool(_EMAIL.search(text) or _PHONE.search(text) or _RRN.search(text))


def has_instruction_pattern(text: str) -> bool:
    return any(pattern.search(text) for pattern in _INSTRUCTION_PATTERNS)


def bigrams(text: str) -> set[str]:
    compact = compact_text(text)
    if len(compact) < 2:
        return {compact} if compact else set()
    return {compact[i : i + 2] for i in range(len(compact) - 1)}
