from __future__ import annotations

from typing import Any


def shell_quote(value: str) -> str:
    return "'" + value.replace("'", "'\\''") + "'"


def to_curl(flow: dict[str, Any], proxy: str = "http://127.0.0.1:8888") -> str:
    parts = [
        f"curl -s -x {proxy} -X {flow.get('method') or 'GET'} {shell_quote(str(flow.get('url') or ''))}"
    ]
    headers = ((flow.get("request") or {}).get("headers")) or {}
    for name, value in headers.items():
        parts.append(f"-H {shell_quote(f'{name}: {value}')}")
    body = (flow.get("request") or {}).get("body")
    if body:
        parts.append(f"--data-raw {shell_quote(str(body))}")
    return " \\\n  ".join(parts)
