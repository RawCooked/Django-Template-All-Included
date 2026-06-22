"""Re-exports of named throttle scopes for the auth flow."""

from __future__ import annotations

from common.throttles import LoginThrottle, RegisterThrottle, ResetThrottle, SensitiveActionThrottle

__all__ = ["LoginThrottle", "RegisterThrottle", "ResetThrottle", "SensitiveActionThrottle"]
