"""
Health & readiness endpoints.

* /health/  — liveness. Process is alive. No DB call (must NEVER fail under load).
* /ready/   — readiness. DB & cache reachable. Used by load balancers.

Mounted in config/urls.py.
"""

from __future__ import annotations

from typing import Any

from django.db import connection
from django.core.cache import cache
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthView(APIView):
    """Liveness — must be fast and always succeed if the process is up."""

    permission_classes = (AllowAny,)
    authentication_classes = ()
    throttle_classes = ()

    def get(self, request: Request) -> Response:
        return Response({"status": "ok"})


class ReadyView(APIView):
    """Readiness — checks DB & cache. Returns 503 if any dep fails."""

    permission_classes = (AllowAny,)
    authentication_classes = ()
    throttle_classes = ()

    def get(self, request: Request) -> Response:
        checks: dict[str, str] = {}
        overall_ok = True

        # DB
        try:
            with connection.cursor() as cur:
                cur.execute("SELECT 1;")
                cur.fetchone()
            checks["db"] = "ok"
        except Exception as exc:  # noqa: BLE001
            checks["db"] = f"error: {exc}"
            overall_ok = False

        # Cache
        try:
            cache.set("health:probe", "ok", 5)
            checks["cache"] = "ok" if cache.get("health:probe") == "ok" else "error: roundtrip failed"
            if not checks["cache"].startswith("ok"):
                overall_ok = False
        except Exception as exc:  # noqa: BLE001
            checks["cache"] = f"error: {exc}"
            overall_ok = False

        payload: dict[str, Any] = {"status": "ok" if overall_ok else "degraded", **checks}
        return Response(payload, status=status.HTTP_200_OK if overall_ok else status.HTTP_503_SERVICE_UNAVAILABLE)
