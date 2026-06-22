"""User-specific permissions."""

from __future__ import annotations

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsSelfOrAdmin(BasePermission):
    """Allow user to act on themselves; admins on anyone."""

    def has_object_permission(self, request: Request, view: APIView, obj: object) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if getattr(request.user, "role", None) == "admin" or request.user.is_superuser:
            return True
        return obj == request.user
