"""
Base abstract models — reusable building blocks for every domain model.

Composition rule
----------------
Pick exactly what you need. Don't inherit ``AuditModel`` if you don't need
``created_by``/``updated_by``. Don't inherit ``SoftDeleteModel`` unless you
have a clear reason — soft delete adds query complexity and FK gotchas.

Composability example::

    class Article(TimestampedModel, SoftDeleteModel):
        title = models.CharField(max_length=200)
"""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from django.conf import settings
from django.db import models
from django.utils import timezone

if TYPE_CHECKING:
    from django.db.models.manager import Manager


# ─────────────────────────────────────────────────────────────────────────────
# Soft-delete manager
# ─────────────────────────────────────────────────────────────────────────────
class SoftDeleteQuerySet(models.QuerySet):
    """Default queryset hides soft-deleted rows. Use ``.with_deleted()`` to see them."""

    def delete(self) -> tuple[int, dict[str, int]]:
        return self.update(deleted_at=timezone.now()), {}

    def hard_delete(self) -> tuple[int, dict[str, int]]:
        return super().delete()

    def alive(self) -> SoftDeleteQuerySet:
        return self.filter(deleted_at__isnull=True)

    def dead(self) -> SoftDeleteQuerySet:
        return self.filter(deleted_at__isnull=False)


class SoftDeleteManager(models.Manager):
    """Returns only non-deleted records by default."""

    def get_queryset(self) -> SoftDeleteQuerySet:
        return SoftDeleteQuerySet(self.model, using=self._db).filter(deleted_at__isnull=True)

    def with_deleted(self) -> SoftDeleteQuerySet:
        return SoftDeleteQuerySet(self.model, using=self._db)

    def deleted_only(self) -> SoftDeleteQuerySet:
        return SoftDeleteQuerySet(self.model, using=self._db).filter(deleted_at__isnull=False)


# ─────────────────────────────────────────────────────────────────────────────
# Abstract models
# ─────────────────────────────────────────────────────────────────────────────
class TimestampedModel(models.Model):
    """Adds ``created_at`` & ``updated_at``. Use on most domain models."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ("-created_at",)


class UUIDModel(models.Model):
    """Use when public IDs must not leak sequential info (e.g. /users/<uuid>/)."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """
    Mark rows as deleted without removing them.

    ⚠️ Trade-offs:
    - All queries silently filter ``deleted_at IS NULL`` → indexes must include it.
    - Unique constraints break (deleted row still occupies the unique value).
      Use ``UniqueConstraint(condition=Q(deleted_at__isnull=True))`` to fix.
    - FK cascades behave normally — soft-deleted parent's children remain.

    Only inherit when you genuinely need recovery (legal, audit, undo UX).
    """

    deleted_at = models.DateTimeField(null=True, blank=True, db_index=True)

    objects: Manager = SoftDeleteManager()
    all_objects: Manager = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using: str | None = None, keep_parents: bool = False) -> tuple[int, dict[str, int]]:  # type: ignore[override]
        self.deleted_at = timezone.now()
        self.save(update_fields=["deleted_at"])
        return 1, {self._meta.label: 1}

    def hard_delete(self, using: str | None = None, keep_parents: bool = False) -> tuple[int, dict[str, int]]:
        return super().delete(using=using, keep_parents=keep_parents)

    def restore(self) -> None:
        self.deleted_at = None
        self.save(update_fields=["deleted_at"])


class AuditModel(TimestampedModel):
    """
    Adds ``created_by`` / ``updated_by`` on top of timestamps.

    These fields are auto-populated by ``common.middleware.AuditMiddleware``
    (optional) or set explicitly in services. Nullable because system actions
    (signals, management commands) have no user.
    """

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        editable=False,
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
        editable=False,
    )

    class Meta:
        abstract = True
        ordering = ("-created_at",)
