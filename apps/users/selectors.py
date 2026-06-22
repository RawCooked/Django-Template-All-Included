"""
Selectors — complex read-only queries.

Why separate from services?
---------------------------
Services mutate; selectors read. Splitting keeps each file small and makes
caching trivially safe (cache the selector, never the service).
"""

from __future__ import annotations

from datetime import timedelta

from django.db.models import QuerySet
from django.utils import timezone

from .models import User


def active_users() -> QuerySet[User]:
    return User.objects.filter(is_active=True)


def recently_active_users(*, minutes: int = 15) -> QuerySet[User]:
    threshold = timezone.now() - timedelta(minutes=minutes)
    return active_users().filter(last_activity_at__gte=threshold)


def users_by_role(role: str) -> QuerySet[User]:
    return active_users().filter(role=role)
