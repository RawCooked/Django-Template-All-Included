"""
UserService — business operations on users.

All multi-step / side-effectful logic on users belongs here, not in views.
Public methods take keyword-only args and are fully type-hinted.
"""

from __future__ import annotations

from typing import Any

import structlog
from django.db import transaction
from django.utils import timezone

from common.enums import Role

from .models import User, UserActivity

logger = structlog.get_logger("barebones.users")


class UserService:
    """Static methods only — no instance state."""

    @staticmethod
    @transaction.atomic
    def update_profile(*, user: User, **fields: Any) -> User:
        """Updates allowed profile fields on a user."""
        allowed = {"full_name", "avatar", "bio", "phone", "locale", "timezone"}
        for key, value in fields.items():
            if key in allowed:
                setattr(user, key, value)
        user.updated_by = user  # self-update audit
        user.save()
        logger.info("user.profile_updated", user_id=user.id, fields=list(fields.keys()))
        return user

    @staticmethod
    @transaction.atomic
    def change_role(*, actor: User, target: User, new_role: Role) -> User:
        """Admin operation. Record the change in UserActivity."""
        old_role = target.role
        target.role = new_role.value if isinstance(new_role, Role) else new_role
        target.updated_by = actor
        target.save(update_fields=["role", "updated_by", "updated_at"])
        UserActivity.objects.create(
            user=target,
            action=UserActivity.Action.ROLE_CHANGED,
            metadata={"by": str(actor.id), "from": old_role, "to": target.role},
        )
        logger.info("user.role_changed", user_id=target.id, by=actor.id, old=old_role, new=target.role)
        return target

    @staticmethod
    @transaction.atomic
    def deactivate(*, actor: User, target: User, reason: str = "") -> User:
        target.is_active = False
        target.updated_by = actor
        target.save(update_fields=["is_active", "updated_by", "updated_at"])
        UserActivity.objects.create(
            user=target,
            action=UserActivity.Action.DEACTIVATED,
            metadata={"by": str(actor.id), "reason": reason},
        )
        logger.warning("user.deactivated", user_id=target.id, by=actor.id, reason=reason)
        return target

    @staticmethod
    def record_login(*, user: User, ip: str | None, user_agent: str = "") -> None:
        """Update last_login_ip + write activity. Called from auth flow."""
        user.last_login_ip = ip
        user.last_activity_at = timezone.now()
        user.save(update_fields=["last_login_ip", "last_activity_at"])
        UserActivity.objects.create(
            user=user,
            action=UserActivity.Action.LOGIN,
            ip_address=ip,
            user_agent=user_agent[:400],
        )
