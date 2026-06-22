"""
Custom middleware.

* RequestIDMiddleware — assigns a UUID to every request, propagates to logs
  + ``X-Request-ID`` response header. Indispensable for tracing across services.
* ResponseTimeMiddleware — adds ``X-Response-Time`` (ms) header. Cheap perf signal.
"""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from typing import TYPE_CHECKING

import structlog

if TYPE_CHECKING:
    from django.http import HttpRequest, HttpResponse


REQUEST_ID_HEADER = "X-Request-ID"
RESPONSE_TIME_HEADER = "X-Response-Time"


class RequestIDMiddleware:
    """Attach ``request.request_id`` and echo back in headers + log context."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # Honor incoming header if a load balancer set one (distributed tracing)
        incoming = request.META.get(f"HTTP_{REQUEST_ID_HEADER.upper().replace('-', '_')}")
        request_id = incoming or uuid.uuid4().hex

        request.request_id = request_id  # type: ignore[attr-defined]

        # Bind to structlog context for the rest of this request
        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(request_id=request_id, path=request.path, method=request.method)

        response = self.get_response(request)
        response[REQUEST_ID_HEADER] = request_id
        return response


class ResponseTimeMiddleware:
    """Tracks server-side response time in milliseconds."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        start = time.perf_counter()
        response = self.get_response(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        response[RESPONSE_TIME_HEADER] = f"{elapsed_ms:.1f}ms"
        return response
