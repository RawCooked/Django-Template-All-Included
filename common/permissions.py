"""
Reusable DRF permission classes.

Each class is documented with the intended use-case. Prefer composing
permissions (``permission_classes = [IsAuthenticated, IsOwner]``) over
writing one-off mega-permissions.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from rest_framework.permissions import SAFE_METHODS, BasePermission

if TYPE_CHECKING:
    from django.db.models import Model
    from rest_framework.request import Request
    from rest_framework.views import APIView


class IsOwner(BasePermission):
    """Object-level: pass if ``obj.user == request.user`` or ``obj == request.user``."""

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        if obj == request.user:
            return True
        owner = getattr(obj, "user", None)
        return owner == request.user


class IsOwnerOrReadOnly(IsOwner):
    """Owners write; everyone else reads."""

    def has_object_permission(self, request: Request, view: APIView, obj: Model) -> bool:
        if request.method in SAFE_METHODS:
            return True
        return super().has_object_permission(request, view, obj)


class IsStaffOrReadOnly(BasePermission):
    """Staff write; anyone authenticated reads."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return bool(request.user and request.user.is_staff)


class HasRole(BasePermission):
    """
    Pass if ``request.user.role`` is in the view's ``required_roles``.

    Usage::

        class AdminOnlyView(APIView):
            permission_classes = [HasRole]
            required_roles = {"admin", "staff"}
    """

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False
        required: set[str] = getattr(view, "required_roles", set())
        if not required:
            return True
        return getattr(user, "role", None) in required


class IsVerified(BasePermission):
    """Pass only if user has verified their email."""

    message = "Email verification required."

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = request.user
        return bool(user and user.is_authenticated and getattr(user, "is_verified", False))
