"""
User serializers.

Convention: split READ ↔ WRITE serializers when fields/permissions diverge.
Don't put business logic in serializers — just shape + validate.
"""

from __future__ import annotations

from rest_framework import serializers

from .models import User, UserActivity


class UserReadSerializer(serializers.ModelSerializer):
    """Public-safe representation of a user."""

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "avatar",
            "bio",
            "phone",
            "locale",
            "timezone",
            "role",
            "is_verified",
            "is_active",
            "last_activity_at",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class UserUpdateSerializer(serializers.ModelSerializer):
    """Self-update: a user editing their own profile."""

    class Meta:
        model = User
        fields = (
            "full_name",
            "avatar",
            "bio",
            "phone",
            "locale",
            "timezone",
        )


class UserActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserActivity
        fields = ("id", "action", "ip_address", "user_agent", "metadata", "created_at")
        read_only_fields = fields
