from __future__ import annotations

import base64
import json
import re
from collections.abc import Iterable, Mapping
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

REDACTED = "[REDACTED]"
MAX_BODY_CHARS = 4096
MAX_BINARY_BYTES = 1024

_SECRET_NAMES = {
    "authorization",
    "cookie",
    "set-cookie",
    "proxy-authorization",
    "password",
    "passwd",
    "secret",
    "token",
    "access_token",
    "refresh_token",
    "playbacktoken",
    "pt",
    "api_key",
    "apikey",
    "x-api-key",
    "signature",
    "x-amz-signature",
    "x-amz-credential",
    "x-amz-security-token",
}
_JWT = re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")
_JSON_SECRET = re.compile(
    r'(?i)("(?:password|secret|token|access_token|refresh_token|playbackToken|apiKey)"\s*:\s*)"[^"]*"'
)
_FORM_SECRET = re.compile(
    r"(?i)\b(password|secret|token|access_token|refresh_token|pt|api_key|"
    r"x-amz-signature|x-amz-credential|x-amz-security-token)=([^&\s]+)"
)


def _secret_name(name: str) -> bool:
    lowered = name.strip().lower()
    return lowered in _SECRET_NAMES or lowered.startswith("x-amz-")


def redact_url(url: str) -> str:
    try:
        parts = urlsplit(url)
        query = [
            (name, REDACTED if _secret_name(name) else value)
            for name, value in parse_qsl(parts.query, keep_blank_values=True)
        ]
        # safe="[]" keeps the placeholder readable instead of %5BREDACTED%5D.
        encoded = urlencode(query, safe="[]")
        return urlunsplit((parts.scheme, parts.netloc, parts.path, encoded, parts.fragment))
    except ValueError:
        return redact_text(url)


def redact_headers(headers: Mapping[str, str] | Iterable[tuple[str, str]]) -> dict[str, str]:
    items = headers.items() if hasattr(headers, "items") else headers
    return {
        str(name): REDACTED if _secret_name(str(name)) else redact_text(str(value))
        for name, value in items
    }


def redact_text(value: str) -> str:
    value = _JWT.sub(REDACTED, value)
    value = _JSON_SECRET.sub(rf'\1"{REDACTED}"', value)
    return _FORM_SECRET.sub(rf"\1={REDACTED}", value)


def body_preview(
    content: bytes | None,
    content_type: str | None,
    *,
    include_binary: bool = False,
    redact: bool = True,
) -> str | None:
    if not content:
        return None
    media_type = (content_type or "").lower()
    textual = (
        media_type.startswith("text/")
        or "json" in media_type
        or "xml" in media_type
        or "javascript" in media_type
        or "x-www-form-urlencoded" in media_type
        or "mpegurl" in media_type
    )
    if not textual:
        if not include_binary:
            return None
        preview = content[:MAX_BINARY_BYTES]
        suffix = "\n…[truncated]" if len(content) > MAX_BINARY_BYTES else ""
        return (
            f"[binary preview: {len(preview)} of {len(content)} bytes, base64]\n"
            f"{base64.b64encode(preview).decode('ascii')}{suffix}"
        )
    decoded = content[:MAX_BODY_CHARS].decode("utf-8", errors="replace")
    suffix = "\n…[truncated]" if len(content) > MAX_BODY_CHARS else ""
    text = redact_text(decoded) if redact else decoded
    return text + suffix


def searchable_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True)
