"""
User-related signals.

Kept light. Heavy work belongs in services, not signals (signals are easy
to forget about and hard to test in isolation).
"""

from __future__ import annotations

from typing import Any

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User, UserActivity


@receiver(post_save, sender=User)
def log_user_creation(sender: type[User], instance: User, created: bool, **kwargs: Any) -> None:
    """Record account creation as an activity. Useful for audit trails."""
    if created:
        UserActivity.objects.create(
            user=instance,
            action=UserActivity.Action.REGISTER,
            metadata={"source": "post_save_signal"},
        )
