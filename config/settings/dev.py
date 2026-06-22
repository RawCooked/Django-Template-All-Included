"""
Bare Bones — Development settings.

Optimized for zero-friction local dev:
- DEBUG=True
- SQLite (no Postgres required)
- Console email
- Permissive CORS
- Debug toolbar if installed
"""

from __future__ import annotations

from .base import *  # noqa: F403
from .base import INSTALLED_APPS, MIDDLEWARE, env

DEBUG = True

ALLOWED_HOSTS = ["*"]

# Permissive CORS for local front-ends. NEVER in prod.
CORS_ALLOWED_ORIGINS = env.list(
    "CORS_ALLOWED_ORIGINS",
    default=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
    ],
)

# Email goes to console.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Looser axes in dev — annoying when iterating on login UI.
AXES_FAILURE_LIMIT = 20
AXES_COOLOFF_TIME = 0.05  # ~3 minutes

# Optional dev-only goodies
try:
    import debug_toolbar  # noqa: F401

    INSTALLED_APPS += ["debug_toolbar"]
    MIDDLEWARE.insert(0, "debug_toolbar.middleware.DebugToolbarMiddleware")
    INTERNAL_IPS = ["127.0.0.1"]
except ImportError:
    pass

try:
    import django_extensions  # noqa: F401

    INSTALLED_APPS += ["django_extensions"]
except ImportError:
    pass
