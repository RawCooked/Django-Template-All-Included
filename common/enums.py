"""
Cross-app enums & error catalog.

Why a catalog?
--------------
Front-end / mobile / AI clients should pattern-match on STABLE string codes,
not on translated messages. When the message changes the code stays the same,
so client logic doesn't break.

Add a new error here when you introduce a new failure mode. Never re-use a code.
"""

from __future__ import annotations

from django.db import models


class Role(models.TextChoices):
    """User roles. Keep this list short — most products only need 3-4 roles."""

    USER = "user", "User"
    STAFF = "staff", "Staff"
    ADMIN = "admin", "Admin"


class ErrorCode(models.TextChoices):
    """Stable string codes for every error returned to API clients."""

    # 4xx — client
    VALIDATION_ERROR = "VALIDATION_ERROR", "Validation failed"
    AUTHENTICATION_FAILED = "AUTHENTICATION_FAILED", "Authentication failed"
    NOT_AUTHENTICATED = "NOT_AUTHENTICATED", "Authentication required"
    PERMISSION_DENIED = "PERMISSION_DENIED", "Permission denied"
    NOT_FOUND = "NOT_FOUND", "Resource not found"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED", "HTTP method not allowed"
    THROTTLED = "THROTTLED", "Request throttled"
    CONFLICT = "CONFLICT", "Resource conflict"

    # Domain
    EMAIL_ALREADY_EXISTS = "EMAIL_ALREADY_EXISTS", "Email already registered"
    EMAIL_NOT_VERIFIED = "EMAIL_NOT_VERIFIED", "Email not verified"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS", "Invalid email or password"
    INVALID_TOKEN = "INVALID_TOKEN", "Invalid or expired token"
    USER_INACTIVE = "USER_INACTIVE", "User account is inactive"
    PASSWORD_TOO_WEAK = "PASSWORD_TOO_WEAK", "Password does not meet requirements"
    ACCOUNT_LOCKED = "ACCOUNT_LOCKED", "Account temporarily locked"

    # 5xx — server
    INTERNAL_ERROR = "INTERNAL_ERROR", "Internal server error"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE", "Service temporarily unavailable"
