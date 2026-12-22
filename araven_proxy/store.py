from __future__ import annotations

from collections import deque
from threading import RLock
from typing import Any


class FlowStore:
    def __init__(self, limit: int = 500) -> None:
        self._limit = limit
        self._flows: deque[dict[str, Any]] = deque(maxlen=limit)
        self._lock = RLock()

    @property
    def limit(self) -> int:
        return self._limit

    def set_limit(self, limit: int) -> None:
        with self._lock:
            kept = list(self._flows)[:limit]
            self._limit = limit
            self._flows = deque(kept, maxlen=limit)

    def add(self, flow: dict[str, Any]) -> None:
        with self._lock:
            self._flows.appendleft(flow)

    def get(self, flow_id: str) -> dict[str, Any] | None:
        with self._lock:
            for flow in self._flows:
                if flow.get("id") == flow_id:
                    return flow
        return None

    def all(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._flows)

    def replace_all(self, flows: list[dict[str, Any]]) -> None:
        with self._lock:
            newest_first = list(flows)[: self._limit]
            self._flows = deque(newest_first, maxlen=self._limit)

    def clear(self) -> None:
        with self._lock:
            self._flows.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._flows)
