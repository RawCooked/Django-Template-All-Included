"""
Bare Bones — Production settings.

Strict, secure, observable. Fails fast on misconfiguration.
"""

from __future__ import annotations

import sys

from .base import *  # noqa: F403
from .base import LOGGING, env

# ─────────────────────────────────────────────────────────────
# Hard requirements — fail at import time, not at runtime.
# ─────────────────────────────────────────────────────────────
DEBUG = False

SECRET_KEY = env("SECRET_KEY")
if SECRET_KEY in ("", "unsafe-dev-key-do-not-use-in-prod") or len(SECRET_KEY) < 50:
    sys.exit("FATAL: SECRET_KEY must be set to a strong value in production (≥ 50 chars).")

ALLOWED_HOSTS = env.list("ALLOWED_HOSTS")
if not ALLOWED_HOSTS or "*" in ALLOWED_HOSTS:
    sys.exit("FATAL: ALLOWED_HOSTS must be explicitly set in production (no wildcard).")

# CORS whitelist — explicit only
CORS_ALLOWED_ORIGINS = env.list("CORS_ALLOWED_ORIGINS")
if not CORS_ALLOWED_ORIGINS:
    sys.exit("FATAL: CORS_ALLOWED_ORIGINS must be set in production.")

# ─────────────────────────────────────────────────────────────
# HTTPS / cookies
# ─────────────────────────────────────────────────────────────
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
SECURE_HSTS_SECONDS = 31_536_000  # 1 year
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

SESSION_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Lax"
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=[])

X_FRAME_OPTIONS = "DENY"

# ─────────────────────────────────────────────────────────────
# Email — real SMTP required
# ─────────────────────────────────────────────────────────────
EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = env("EMAIL_HOST")
EMAIL_PORT = env.int("EMAIL_PORT", default=587)
EMAIL_HOST_USER = env("EMAIL_HOST_USER")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=True)

# ─────────────────────────────────────────────────────────────
# Logging — JSON for prod aggregators
# ─────────────────────────────────────────────────────────────
LOGGING["handlers"]["console"]["formatter"] = "json"

# ─────────────────────────────────────────────────────────────
# Sentry — opt-in via DSN
# ─────────────────────────────────────────────────────────────
SENTRY_DSN = env("SENTRY_DSN", default="")
if SENTRY_DSN:
    try:
        import sentry_sdk
        from sentry_sdk.integrations.django import DjangoIntegration

        sentry_sdk.init(
            dsn=SENTRY_DSN,
            integrations=[DjangoIntegration()],
            traces_sample_rate=env.float("SENTRY_TRACES_RATE", default=0.1),
            send_default_pii=False,
            environment=env("ENVIRONMENT", default="production"),
        )
    except ImportError:
        pass  # sentry-sdk not installed
