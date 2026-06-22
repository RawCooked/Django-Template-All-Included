"""
Helpers for the standardized success envelope.

The error envelope is built automatically by ``common.exceptions``. Use the
helpers here only when you need to wrap a successful response by hand
(most DRF generic views already produce ``data`` — you can leave them as-is
and add a wrapping renderer later if you want a globally enforced envelope).

Why opt-in rather than a global renderer?
-----------------------------------------
A global renderer breaks pagination metadata and 3rd-party libs (drf-spectacular,
django-rest-auth, etc.). Opt-in keeps things simple while letting you wrap
critical endpoints uniformly.
"""

from __future__ import annotations

from typing import Any

from rest_framework import status as http_status
from rest_framework.response import Response


class APIResponse:
    """Tiny static helper. Use only when explicit envelope is desired."""

    @staticmethod
    def success(
        data: Any = None,
        *,
        meta: dict[str, Any] | None = None,
        status: int = http_status.HTTP_200_OK,
        headers: dict[str, str] | None = None,
    ) -> Response:
        payload: dict[str, Any] = {"success": True, "data": data}
        if meta is not None:
            payload["meta"] = meta
        return Response(payload, status=status, headers=headers)

    @staticmethod
    def created(data: Any = None, **kwargs: Any) -> Response:
        return APIResponse.success(data, status=http_status.HTTP_201_CREATED, **kwargs)

    @staticmethod
    def no_content() -> Response:
        return Response(status=http_status.HTTP_204_NO_CONTENT)
