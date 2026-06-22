"""Tests for the login flow."""

from __future__ import annotations

from typing import Any

import pytest

from apps.users.tests.factories import UserFactory

URL = "/api/v1/auth/login/"


@pytest.mark.django_db
class TestLogin:
    def test_login_returns_tokens(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True, password="StrongPass!2026")
        resp = api_client.post(
            URL, {"email": user.email, "password": "StrongPass!2026"}, format="json"
        )
        assert resp.status_code == 200, resp.data
        assert "access" in resp.data["data"]
        assert "refresh" in resp.data["data"]

    def test_login_invalid_password(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True, password="StrongPass!2026")
        resp = api_client.post(
            URL, {"email": user.email, "password": "wrong"}, format="json"
        )
        assert resp.status_code == 401
        assert resp.data["error"]["code"] == "INVALID_CREDENTIALS"

    def test_login_unverified_blocked(self, api_client: Any) -> None:
        user = UserFactory(is_verified=False, password="StrongPass!2026")
        resp = api_client.post(
            URL, {"email": user.email, "password": "StrongPass!2026"}, format="json"
        )
        assert resp.status_code == 403
        assert resp.data["error"]["code"] == "EMAIL_NOT_VERIFIED"

    def test_login_inactive_blocked(self, api_client: Any) -> None:
        user = UserFactory(is_verified=True, is_active=False, password="StrongPass!2026")
        resp = api_client.post(
            URL, {"email": user.email, "password": "StrongPass!2026"}, format="json"
        )
        assert resp.status_code == 403
        assert resp.data["error"]["code"] == "USER_INACTIVE"

    def test_login_unknown_email(self, api_client: Any) -> None:
        resp = api_client.post(
            URL, {"email": "nobody@x.com", "password": "StrongPass!2026"}, format="json"
        )
        assert resp.status_code == 401
