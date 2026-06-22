"""
Bare Bones — Test settings.

Fast, isolated, in-memory.
"""

from __future__ import annotations

from .base import *  # noqa: F403

DEBUG = False
SECRET_KEY = "test-secret-key-not-for-prod"  # noqa: S105

# In-memory SQLite for speed
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    },
}

# Fastest password hasher — DO NOT use outside tests
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Email captured by django.core.mail.outbox
EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"

# Disable rate limits in tests
REST_FRAMEWORK = {
    **{k: v for k, v in globals().get("REST_FRAMEWORK", {}).items()},
    "DEFAULT_THROTTLE_CLASSES": (),
    "DEFAULT_THROTTLE_RATES": {},
}

# Disable axes in tests
AXES_ENABLED = False

# Sync task execution in tests
CELERY_TASK_ALWAYS_EAGER = True

# Silence migrations for speed
class DisableMigrations:
    def __contains__(self, item: str) -> bool:
        return True

    def __getitem__(self, item: str) -> None:
        return None


MIGRATION_MODULES = DisableMigrations()
