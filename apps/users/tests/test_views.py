"""Tests for the /api/v1/users/ endpoints."""

from __future__ import annotations

from typing import Any

import pytest


@pytest.mark.django_db
class TestMeEndpoint:
    URL = "/api/v1/users/me/"

    def test_get_me_requires_auth(self, api_client: Any) -> None:
        resp = api_client.get(self.URL)
        assert resp.status_code == 401

    def test_get_me_returns_self(self, auth_client: Any, verified_user: Any) -> None:
        resp = auth_client.get(self.URL)
        assert resp.status_code == 200
        assert resp.data["email"] == verified_user.email

    def test_patch_me_updates_profile(self, auth_client: Any) -> None:
        resp = auth_client.patch(self.URL, {"full_name": "New Name", "bio": "Hello"}, format="json")
        assert resp.status_code == 200, resp.data
        assert resp.data["full_name"] == "New Name"


@pytest.mark.django_db
class TestUserListAdminOnly:
    URL = "/api/v1/users/"

    def test_anon_forbidden(self, api_client: Any) -> None:
        assert api_client.get(self.URL).status_code == 401

    def test_user_forbidden(self, auth_client: Any) -> None:
        assert auth_client.get(self.URL).status_code == 403

    def test_admin_ok(self, admin_client: Any) -> None:
        resp = admin_client.get(self.URL)
        assert resp.status_code == 200
