"""Структуроване JSON-логування та збір метрик HTTP-запитів."""

from __future__ import annotations

import json
import math
import sys
import threading
import time
import uuid
from collections import deque
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime

from fastapi import Request, Response


def emit_json_log(payload: dict[str, object]) -> None:
    """Записує один структурований JSON-рядок у stdout."""
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


class MetricsStore:
    """Потокобезпечний збирач лічильників та затримок HTTP-запитів."""

    def __init__(self, max_samples: int = 5000) -> None:
        self._lock = threading.Lock()
        self._requests_total = 0
        self._errors_total = 0
        self._status_codes: dict[str, int] = {}
        self._durations_ms: deque[float] = deque(maxlen=max_samples)

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self._requests_total += 1
            if status >= 500:
                self._errors_total += 1
            key = str(status)
            self._status_codes[key] = self._status_codes.get(key, 0) + 1
            self._durations_ms.append(duration_ms)

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            durations = sorted(self._durations_ms)
            if not durations:
                p95 = 0.0
            else:
                index = max(0, math.ceil(0.95 * len(durations)) - 1)
                p95 = round(durations[index], 2)
            return {
                "requests_total": self._requests_total,
                "errors_total": self._errors_total,
                "status_codes": dict(self._status_codes),
                "duration_ms_p95": p95,
            }


metrics = MetricsStore()


async def observability_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Логує кожен HTTP-запит у JSON, додає X-Request-ID і оновлює метрики."""
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    started = time.perf_counter()

    try:
        response = await call_next(request)
    except Exception as exc:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics.record(500, duration_ms)
        emit_json_log(
            {
                "ts": datetime.now(UTC).isoformat(),
                "level": "error",
                "event": "http_request_error",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": 500,
                "duration_ms": duration_ms,
                "error": type(exc).__name__,
            }
        )
        raise

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    status = response.status_code
    level = "error" if status >= 500 else "warning" if status >= 400 else "info"
    metrics.record(status, duration_ms)
    response.headers["X-Request-ID"] = request_id
    emit_json_log(
        {
            "ts": datetime.now(UTC).isoformat(),
            "level": level,
            "event": "http_request",
            "request_id": request_id,
            "method": request.method,
            "path": request.url.path,
            "status": status,
            "duration_ms": duration_ms,
        }
    )
    return response
