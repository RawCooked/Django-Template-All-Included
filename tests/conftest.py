"""
Global pytest fixtures.

Imports the factories from each app and exposes them as named fixtures.
Keep this file thin — heavy domain fixtures live alongside the app.
"""

from __future__ import annotations

from typing import Any

import pytest
from rest_framework.test import APIClient

from apps.users.tests.factories import UserFactory


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def user(db) -> Any:  # noqa: ARG001
    return UserFactory()


@pytest.fixture
def verified_user(db) -> Any:  # noqa: ARG001
    return UserFactory(is_verified=True)


@pytest.fixture
def admin_user(db) -> Any:  # noqa: ARG001
    return UserFactory(is_staff=True, is_superuser=True, is_verified=True, role="admin")


@pytest.fixture
def auth_client(api_client: APIClient, verified_user: Any) -> APIClient:
    """APIClient with the verified_user authenticated via force_authenticate."""
    api_client.force_authenticate(user=verified_user)
    return api_client


@pytest.fixture
def admin_client(api_client: APIClient, admin_user: Any) -> APIClient:
    api_client.force_authenticate(user=admin_user)
    return api_client
