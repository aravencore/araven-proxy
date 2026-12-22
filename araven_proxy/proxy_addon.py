from __future__ import annotations

import json
import queue
import threading
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any

from mitmproxy import http

from araven_proxy.network import env
from araven_proxy.redact import body_preview, redact_headers, redact_url


def _kind(url: str, content_type: str) -> str:
    lowered = url.lower()
    if "license" in lowered:
        return "license"
    if ".m3u8" in lowered or "mpegurl" in content_type.lower():
        return "manifest"
    if "/enc/" in lowered or lowered.endswith(".ts"):
        return "segment"
    if "/api/" in lowered:
        return "api"
    return "other"


class AravenFlowAddon:
    def __init__(self) -> None:
        self.ingest_url = env(
            "ARAVEN_PROXY_INGEST_URL",
            "http://127.0.0.1:9090/api/flows",
        )
        self._queue: queue.Queue[dict[str, Any] | None] = queue.Queue(maxsize=1000)
        self._worker = threading.Thread(target=self._send_loop, daemon=True)
        self._worker.start()

    def response(self, flow: http.HTTPFlow) -> None:
        self._enqueue(self._serialize(flow))

    def error(self, flow: http.HTTPFlow) -> None:
        self._enqueue(self._serialize(flow))

    def done(self) -> None:
        try:
            self._queue.put_nowait(None)
        except queue.Full:
            pass

    def _enqueue(self, item: dict[str, Any]) -> None:
        try:
            self._queue.put_nowait(item)
        except queue.Full:
            # Keep playback responsive; dropping inspector telemetry is preferable
            # to blocking media traffic.
            pass

    def _serialize(self, flow: http.HTTPFlow) -> dict[str, Any]:
        request = flow.request
        response = flow.response
        request_type = request.headers.get("content-type", "")
        response_type = response.headers.get("content-type", "") if response else ""
        kind = _kind(request.pretty_url, response_type)
        response_preview_type = (
            "application/vnd.apple.mpegurl" if kind == "manifest" else response_type
        )
        started = request.timestamp_start
        ended = response.timestamp_end if response and response.timestamp_end else started
        try:
            request_content = request.content
        except ValueError:
            request_content = request.raw_content
        try:
            response_content = response.content if response else None
        except ValueError:
            response_content = response.raw_content if response else None
        request_headers = {str(name): str(value) for name, value in request.headers.items()}
        response_headers = (
            {str(name): str(value) for name, value in response.headers.items()} if response else {}
        )
        payload = {
            "id": flow.id,
            "timestamp": datetime.fromtimestamp(started, timezone.utc).isoformat(),
            "method": request.method,
            "url": redact_url(request.pretty_url),
            "host": request.pretty_host,
            "path": request.path.split("?", 1)[0],
            "status": response.status_code if response else 0,
            "reason": response.reason if response else "",
            "kind": kind,
            "durationMs": max(0, round((ended - started) * 1000)),
            "requestBytes": len(request.raw_content or b""),
            "responseBytes": len(response.raw_content or b"") if response else 0,
            "request": {
                "headers": redact_headers(request.headers),
                "body": body_preview(request_content, request_type),
            },
            "response": {
                "headers": redact_headers(response.headers) if response else {},
                "body": body_preview(
                    response_content,
                    response_preview_type,
                    include_binary=kind == "segment",
                )
                if response
                else None,
            },
            "error": str(flow.error) if flow.error else None,
            "secret": {
                "url": request.pretty_url,
                "request": {
                    "headers": request_headers,
                    "body": body_preview(request_content, request_type, redact=False),
                },
                "response": {
                    "headers": response_headers,
                    "body": body_preview(
                        response_content,
                        response_preview_type,
                        include_binary=kind == "segment",
                        redact=False,
                    )
                    if response
                    else None,
                },
            },
        }
        if env("ARAVEN_PROXY_PRO_CAPTURE") == "1":
            payload["replay"] = {
                "method": request.method,
                "url": request.pretty_url,
                "headers": {str(name): str(value) for name, value in request.headers.items()},
                "body": body_preview(request_content, request_type) or "",
            }
        return payload

    def _send_loop(self) -> None:
        while True:
            item = self._queue.get()
            if item is None:
                return
            payload = json.dumps(item).encode("utf-8")
            request = urllib.request.Request(
                self.ingest_url,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=2):
                    pass
            except (urllib.error.URLError, TimeoutError, OSError):
                # The browser server may be restarting. Never affect proxied traffic.
                pass


addons = [AravenFlowAddon()]
