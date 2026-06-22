"""
User admin — a usable mini back-office out of the box.

Conventions enforced (see plan §4.4):
- ≥4 columns in list_display
- list_filter on status/role
- search on identifiers
- read-only on timestamps & IDs
- fieldsets grouped logically
- custom actions (verify, deactivate)
"""

from __future__ import annotations

from typing import Any

from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.http import HttpRequest
from django.utils.html import format_html

from .models import User, UserActivity


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    ordering = ("-created_at",)
    list_display = ("email", "full_name", "role_badge", "is_active", "is_verified", "last_activity_at", "created_at")
    list_display_links = ("email", "full_name")
    list_filter = ("role", "is_active", "is_verified", "is_staff", "is_superuser")
    search_fields = ("email", "full_name", "phone")
    readonly_fields = ("id", "created_at", "updated_at", "last_login", "last_activity_at", "last_login_ip")
    list_per_page = 25
    actions = ("mark_verified", "deactivate_users", "reactivate_users")

    fieldsets = (
        ("Identity", {"fields": ("email", "full_name", "password")}),
        ("Profile", {"fields": ("avatar", "bio", "phone", "locale", "timezone")}),
        ("Role & permissions", {"fields": ("role", "is_active", "is_verified", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("Activity", {"fields": ("last_login", "last_activity_at", "last_login_ip")}),
        ("Audit", {"fields": ("id", "created_at", "updated_at", "created_by", "updated_by")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "password1", "password2", "role", "is_active"),
        }),
    )

    @admin.display(description="Role", ordering="role")
    def role_badge(self, obj: User) -> str:
        colors = {"admin": "#dc2626", "staff": "#d97706", "user": "#2563eb"}
        color = colors.get(obj.role, "#6b7280")
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 8px;border-radius:10px;font-size:11px;">{}</span>',
            color,
            obj.role,
        )

    @admin.action(description="Mark selected users as verified")
    def mark_verified(self, request: HttpRequest, queryset: Any) -> None:
        updated = queryset.update(is_verified=True)
        self.message_user(request, f"{updated} user(s) verified.", messages.SUCCESS)

    @admin.action(description="Deactivate selected users")
    def deactivate_users(self, request: HttpRequest, queryset: Any) -> None:
        updated = queryset.update(is_active=False)
        self.message_user(request, f"{updated} user(s) deactivated.", messages.WARNING)

    @admin.action(description="Reactivate selected users")
    def reactivate_users(self, request: HttpRequest, queryset: Any) -> None:
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} user(s) reactivated.", messages.SUCCESS)


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ("action", "user", "ip_address", "created_at")
    list_filter = ("action", "created_at")
    search_fields = ("user__email", "ip_address")
    readonly_fields = ("user", "action", "ip_address", "user_agent", "metadata", "created_at")
    date_hierarchy = "created_at"
    list_per_page = 50

    def has_add_permission(self, request: HttpRequest) -> bool:
        return False  # Activities are system-generated only
