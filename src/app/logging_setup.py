from __future__ import annotations

import json
import logging
import sys
import time
import uuid
from collections import deque
from datetime import datetime, timezone
from threading import Lock
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, object] = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname.lower(),
            "event": getattr(record, "event", "log"),
        }
        for key in ("request_id", "method", "path", "status", "duration_ms", "error"):
            value = getattr(record, key, None)
            if value is not None:
                payload[key] = value
        if record.getMessage():
            payload["message"] = record.getMessage()
        return json.dumps(payload, ensure_ascii=False)


class MetricsStore:
    def __init__(self, max_samples: int = 10_000) -> None:
        self._lock = Lock()
        self.requests_total = 0
        self.errors_total = 0
        self.status_codes: dict[str, int] = {}
        self._durations: deque[float] = deque(maxlen=max_samples)

    def record(self, status: int, duration_ms: float) -> None:
        with self._lock:
            self.requests_total += 1
            if status >= 500:
                self.errors_total += 1
            key = str(status)
            self.status_codes[key] = self.status_codes.get(key, 0) + 1
            self._durations.append(duration_ms)

    def p95(self) -> float:
        with self._lock:
            if not self._durations:
                return 0.0
            ordered = sorted(self._durations)
            idx = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
            return round(ordered[idx], 2)

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            codes = dict(sorted(self.status_codes.items(), key=lambda x: x[0]))
            return {
                "requests_total": self.requests_total,
                "errors_total": self.errors_total,
                "status_codes": codes,
                "duration_ms_p95": self.p95(),
            }


metrics_store = MetricsStore()
logger = logging.getLogger("app.observability")


def configure_logging(level: str = "info") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level.upper())
    logger.setLevel(level.upper())
    logger.propagate = True


class RequestObservabilityMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        request_id = uuid.uuid4().hex[:8]
        started = time.perf_counter()
        try:
            response = await call_next(request)
        except Exception as exc:
            duration_ms = round((time.perf_counter() - started) * 1000, 2)
            metrics_store.record(500, duration_ms)
            logger.error(
                "",
                extra={
                    "event": "request",
                    "request_id": request_id,
                    "method": request.method,
                    "path": request.url.path,
                    "status": 500,
                    "duration_ms": duration_ms,
                    "error": type(exc).__name__,
                },
            )
            raise

        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        metrics_store.record(response.status_code, duration_ms)
        if response.status_code >= 500:
            log_fn = logger.error
        elif response.status_code >= 400:
            log_fn = logger.warning
        else:
            log_fn = logger.info

        log_fn(
            "",
            extra={
                "event": "request",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": duration_ms,
            },
        )
        response.headers["X-Request-ID"] = request_id
        return response
