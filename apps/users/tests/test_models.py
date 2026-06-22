"""Smoke tests on the User model & manager."""

from __future__ import annotations

import pytest
from django.contrib.auth import get_user_model

User = get_user_model()


@pytest.mark.django_db
class TestUserManager:
    def test_create_user_lowercases_email(self) -> None:
        u = User.objects.create_user(email="FOO@Bar.com", password="StrongPass!2026")
        assert u.email == "foo@bar.com"
        assert u.check_password("StrongPass!2026")
        assert not u.is_staff
        assert not u.is_superuser

    def test_create_user_requires_email(self) -> None:
        with pytest.raises(ValueError):
            User.objects.create_user(email="", password="x")

    def test_create_superuser(self) -> None:
        u = User.objects.create_superuser(email="root@x.com", password="StrongPass!2026")
        assert u.is_staff and u.is_superuser
        assert u.role == "admin"
        assert u.is_verified


@pytest.mark.django_db
class TestUserModel:
    def test_string_repr(self) -> None:
        u = User.objects.create_user(email="a@b.c", password="StrongPass!2026")
        assert str(u) == "a@b.c"

    def test_get_short_name(self) -> None:
        u = User.objects.create_user(email="alice@x.com", password="StrongPass!2026", full_name="Alice Doe")
        assert u.get_short_name() == "Alice"

    def test_touch_activity(self) -> None:
        u = User.objects.create_user(email="t@x.com", password="StrongPass!2026")
        assert u.last_activity_at is None
        u.touch_activity()
        assert u.last_activity_at is not None
