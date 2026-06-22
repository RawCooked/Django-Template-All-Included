"""
User model — custom from day 1.

Important
---------
* USERNAME_FIELD = "email" (no username column).
* Profile fields embedded directly (per architecture decision — see plan).
* Soft delete NOT enabled by default. Add ``SoftDeleteModel`` to MRO if your
  product needs account recovery / GDPR right-to-be-forgotten with audit.
"""

from __future__ import annotations

from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from common.enums import Role
from common.models import AuditModel
from common.validators import validate_phone

from .managers import CustomUserManager


class User(AbstractBaseUser, PermissionsMixin, AuditModel):
    """Application user. Email-as-username."""

    # ── Identity ─────────────────────────────────────────────
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=255, blank=True)

    # ── Profile (embedded) ───────────────────────────────────
    avatar = models.ImageField(upload_to="avatars/", null=True, blank=True)
    bio = models.TextField(blank=True, max_length=500)
    phone = models.CharField(max_length=20, blank=True, validators=[validate_phone])
    locale = models.CharField(max_length=10, default="en")
    timezone = models.CharField(max_length=50, default="UTC")

    # ── Role & permissions ───────────────────────────────────
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.USER,
        db_index=True,
    )

    # ── Status ───────────────────────────────────────────────
    is_active = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)

    # ── Activity ─────────────────────────────────────────────
    last_activity_at = models.DateTimeField(null=True, blank=True)
    last_login_ip = models.GenericIPAddressField(null=True, blank=True)

    objects = CustomUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []  # email + password are required by default

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ("-date_joined",) if False else ("-created_at",)
        indexes = [
            models.Index(fields=["role", "is_active"]),
            models.Index(fields=["is_verified", "is_active"]),
        ]

    def __str__(self) -> str:
        return self.email

    # ── Helpers ──────────────────────────────────────────────
    @property
    def date_joined(self) -> "models.DateTimeField | object":  # alias for Django admin habit
        return self.created_at

    def get_full_name(self) -> str:
        return self.full_name or self.email

    def get_short_name(self) -> str:
        return self.full_name.split(" ")[0] if self.full_name else self.email.split("@")[0]

    def touch_activity(self) -> None:
        """Cheap update — call from a middleware or sparingly to avoid write storms."""
        self.last_activity_at = timezone.now()
        self.save(update_fields=["last_activity_at"])


class UserActivity(models.Model):
    """
    Lightweight audit log: who did what.

    Append-only. Use cursor pagination when listing.
    """

    class Action(models.TextChoices):
        LOGIN = "login", "Login"
        LOGIN_FAILED = "login_failed", "Login failed"
        LOGOUT = "logout", "Logout"
        REGISTER = "register", "Register"
        EMAIL_VERIFIED = "email_verified", "Email verified"
        PASSWORD_RESET_REQUESTED = "password_reset_requested", "Password reset requested"
        PASSWORD_RESET_CONFIRMED = "password_reset_confirmed", "Password reset confirmed"
        PASSWORD_CHANGED = "password_changed", "Password changed"
        ROLE_CHANGED = "role_changed", "Role changed"
        DEACTIVATED = "deactivated", "Deactivated"

    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="activities",
        null=True,
        blank=True,
    )
    action = models.CharField(max_length=40, choices=Action.choices, db_index=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=400, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "User activity"
        verbose_name_plural = "User activities"
        ordering = ("-created_at",)
        indexes = [models.Index(fields=["user", "-created_at"])]

    def __str__(self) -> str:
        return f"{self.action} @ {self.created_at.isoformat()}"
