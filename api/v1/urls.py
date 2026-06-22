"""
API v1 router.

To add a new app: append a ``path("<prefix>/", include("apps.<name>.urls"))``.
``scripts/create_app.py`` does this automatically.
"""

from __future__ import annotations

from django.urls import include, path

urlpatterns = [
    path("auth/", include("apps.authentication.urls")),
    path("users/", include("apps.users.urls")),
]
