"""
Named throttle scopes — drive rates from settings.

Each scope's rate lives in ``REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']``.
Add throttles to views via ``throttle_classes = [LoginThrottle]``.
"""

from __future__ import annotations

from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle, UserRateThrottle


class AnonBurst(AnonRateThrottle):
    scope = "anon"


class UserSustained(UserRateThrottle):
    scope = "user"


class LoginThrottle(AnonRateThrottle):
    """Per-IP. Combined with django-axes lockout for layered defense."""

    scope = "login"


class RegisterThrottle(AnonRateThrottle):
    scope = "register"


class ResetThrottle(AnonRateThrottle):
    scope = "reset"


class SensitiveActionThrottle(UserRateThrottle):
    """For change-password, role-change, etc."""

    scope = "sensitive"


class ScopedThrottle(ScopedRateThrottle):
    """Drop-in for ``throttle_scope = "..."`` on view classes."""
