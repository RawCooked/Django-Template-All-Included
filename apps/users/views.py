"""
User API views.

* /api/v1/users/me/             — GET/PATCH current user
* /api/v1/users/me/activities/  — GET current user's activity feed
* /api/v1/users/                — Admin-only list & detail
"""

from __future__ import annotations

from typing import Any

from drf_spectacular.utils import extend_schema
from rest_framework import generics, permissions
from rest_framework.request import Request
from rest_framework.response import Response

from common.pagination import StandardCursorPagination

from .filters import UserFilter
from .models import User, UserActivity
from .permissions import IsSelfOrAdmin
from .serializers import UserActivitySerializer, UserReadSerializer, UserUpdateSerializer
from .services import UserService


@extend_schema(tags=["Users"])
class MeView(generics.RetrieveUpdateAPIView):
    """Current user: read or update own profile."""

    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UserReadSerializer

    def get_object(self) -> User:
        return self.request.user  # type: ignore[return-value]

    def get_serializer_class(self) -> type:
        if self.request.method in ("PATCH", "PUT"):
            return UserUpdateSerializer
        return UserReadSerializer

    def perform_update(self, serializer: Any) -> None:
        UserService.update_profile(user=self.request.user, **serializer.validated_data)  # type: ignore[arg-type]


@extend_schema(tags=["Users"])
class MyActivitiesView(generics.ListAPIView):
    """Paginated (cursor) feed of the current user's activities."""

    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = UserActivitySerializer
    pagination_class = StandardCursorPagination

    def get_queryset(self):  # type: ignore[no-untyped-def]
        return UserActivity.objects.filter(user=self.request.user)


@extend_schema(tags=["Users"])
class UserListView(generics.ListAPIView):
    """Admin-only user list with filters & search."""

    permission_classes = (permissions.IsAdminUser,)
    serializer_class = UserReadSerializer
    queryset = User.objects.all()
    filterset_class = UserFilter
    search_fields = ("email", "full_name")
    ordering_fields = ("created_at", "last_activity_at", "email")
    ordering = ("-created_at",)


@extend_schema(tags=["Users"])
class UserDetailView(generics.RetrieveAPIView):
    """Retrieve a single user (self or admin)."""

    permission_classes = (permissions.IsAuthenticated, IsSelfOrAdmin)
    serializer_class = UserReadSerializer
    queryset = User.objects.all()
    lookup_field = "id"
