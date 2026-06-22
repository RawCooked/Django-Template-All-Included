"""
Custom DRF exception handling — standardized error envelope.

Every error response follows::

    {
        "success": false,
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Human-readable summary",
            "details": {...},          # optional, field-level errors
            "request_id": "..."        # for support tickets
        }
    }

Wired in ``REST_FRAMEWORK["EXCEPTION_HANDLER"]``.
"""

from __future__ import annotations

import logging
from typing import Any

from django.core.exceptions import PermissionDenied, ValidationError as DjangoValidationError
from django.http import Http404
from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

from common.enums import ErrorCode

logger = logging.getLogger("barebones.exceptions")


# ─────────────────────────────────────────────────────────────────────────────
# Domain exceptions — raise from services
# ─────────────────────────────────────────────────────────────────────────────
class BareBonesError(exceptions.APIException):
    """Base for all custom domain exceptions. Always raise subclasses, not this."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "An error occurred."
    default_code = ErrorCode.VALIDATION_ERROR.value


class EmailAlreadyExistsError(BareBonesError):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Email already registered."
    default_code = ErrorCode.EMAIL_ALREADY_EXISTS.value


class EmailNotVerifiedError(BareBonesError):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Email not verified."
    default_code = ErrorCode.EMAIL_NOT_VERIFIED.value


class InvalidCredentialsError(BareBonesError):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Invalid email or password."
    default_code = ErrorCode.INVALID_CREDENTIALS.value


class InvalidTokenError(BareBonesError):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Invalid or expired token."
    default_code = ErrorCode.INVALID_TOKEN.value


class UserInactiveError(BareBonesError):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "User account is inactive."
    default_code = ErrorCode.USER_INACTIVE.value


class AccountLockedError(BareBonesError):
    status_code = status.HTTP_423_LOCKED
    default_detail = "Account temporarily locked due to too many failed attempts."
    default_code = ErrorCode.ACCOUNT_LOCKED.value


# ─────────────────────────────────────────────────────────────────────────────
# Mapping DRF / Django built-ins → error codes
# ─────────────────────────────────────────────────────────────────────────────
_EXCEPTION_CODE_MAP: dict[type[Exception], ErrorCode] = {
    exceptions.AuthenticationFailed: ErrorCode.AUTHENTICATION_FAILED,
    exceptions.NotAuthenticated: ErrorCode.NOT_AUTHENTICATED,
    exceptions.PermissionDenied: ErrorCode.PERMISSION_DENIED,
    PermissionDenied: ErrorCode.PERMISSION_DENIED,
    exceptions.NotFound: ErrorCode.NOT_FOUND,
    Http404: ErrorCode.NOT_FOUND,
    exceptions.MethodNotAllowed: ErrorCode.METHOD_NOT_ALLOWED,
    exceptions.Throttled: ErrorCode.THROTTLED,
    exceptions.ValidationError: ErrorCode.VALIDATION_ERROR,
    DjangoValidationError: ErrorCode.VALIDATION_ERROR,
}


def _resolve_code(exc: Exception, default: str) -> str:
    """Map an exception to a stable error code."""
    if isinstance(exc, BareBonesError):
        return exc.default_code
    for cls, code in _EXCEPTION_CODE_MAP.items():
        if isinstance(exc, cls):
            return code.value
    return default


def _extract_message(exc: Exception, data: Any) -> str:
    """Best-effort human-readable summary."""
    if isinstance(exc, BareBonesError):
        return str(exc.default_detail)
    if isinstance(data, dict):
        # DRF puts a single 'detail' for simple errors
        detail = data.get("detail")
        if detail:
            return str(detail)
    if isinstance(data, list) and data:
        return str(data[0])
    return str(exc) or "An error occurred."


def custom_exception_handler(exc: Exception, context: dict[str, Any]) -> Response | None:
    """
    DRF entry point. Wrap every error in the standard envelope.

    Returns ``None`` only for un-recognized exceptions, letting Django show
    the 500 page (or Sentry catch it).
    """
    response = drf_exception_handler(exc, context)

    # Translate Django's PermissionDenied / Http404 (DRF handles these too but be defensive)
    if response is None and isinstance(exc, PermissionDenied | Http404):
        response = Response(status=status.HTTP_403_FORBIDDEN if isinstance(exc, PermissionDenied) else status.HTTP_404_NOT_FOUND)

    if response is None:
        # Truly unhandled — log and let Django/Sentry deal with it.
        logger.exception("Unhandled exception", exc_info=exc)
        return None

    request = context.get("request")
    request_id = getattr(request, "request_id", None) if request else None

    code = _resolve_code(exc, default=ErrorCode.INTERNAL_ERROR.value)
    message = _extract_message(exc, response.data)
    details = response.data if isinstance(response.data, dict | list) else None

    # Strip noise — don't echo back the raw 'detail' if we already lifted it
    if isinstance(details, dict) and set(details.keys()) == {"detail"}:
        details = None

    response.data = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
            "details": details,
            "request_id": request_id,
        },
    }

    # Log 5xx loudly, 4xx quietly
    if response.status_code >= 500:
        logger.error("api.error", extra={"code": code, "status": response.status_code})
    else:
        logger.info("api.client_error", extra={"code": code, "status": response.status_code})

    return response
