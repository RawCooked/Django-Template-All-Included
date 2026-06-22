from __future__ import annotations

from django.apps import AppConfig


class CommonConfig(AppConfig):
    """Infrastructure shared across all domain apps. No business logic."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "common"
    verbose_name = "Common"
