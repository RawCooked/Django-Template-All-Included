#!/usr/bin/env python
"""
Scaffold a new Django app under apps/ with the Bare Bones layout.

Does everything `startapp` doesn't:
  * Creates apps/<name>/ with services.py, serializers.py, urls.py,
    permissions.py, tests/, tests/factories.py
  * Sets correct AppConfig (name = "apps.<name>")
  * Registers "apps.<name>" in config/settings/base.py:LOCAL_APPS
  * Adds include() in api/v1/urls.py
  * Writes a README.md scaffold inside the app

Usage:
  python scripts/create_app.py <name>
  python scripts/create_app.py blog
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from _common import ROOT, err, info, manage, ok, step

# ── Templates ─────────────────────────────────────────────────
APPS_PY = '''from __future__ import annotations

from django.apps import AppConfig


class {class_name}Config(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.{name}"
    label = "{name}"
    verbose_name = "{verbose}"
'''

INIT_PY = ''

MODELS_PY = '''from __future__ import annotations

from django.db import models

from common.models import TimestampedModel


# Example model — delete me.
# class Example(TimestampedModel):
#     title = models.CharField(max_length=200)
'''

SERIALIZERS_PY = '''from __future__ import annotations

from rest_framework import serializers


# class ExampleSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = ...
#         fields = "__all__"
'''

VIEWS_PY = '''from __future__ import annotations

from drf_spectacular.utils import extend_schema
from rest_framework import permissions, viewsets


# @extend_schema(tags=["{verbose}"])
# class ExampleViewSet(viewsets.ModelViewSet):
#     permission_classes = (permissions.IsAuthenticated,)
#     queryset = ...
#     serializer_class = ...
'''

URLS_PY = '''from __future__ import annotations

from django.urls import path

# from . import views

app_name = "{name}"

urlpatterns: list = [
    # path("", views.ExampleViewSet.as_view({{"get": "list"}}), name="example-list"),
]
'''

SERVICES_PY = '''"""Business logic for the {name} app."""

from __future__ import annotations

import structlog

logger = structlog.get_logger("barebones.{name}")


class {class_name}Service:
    """Static service methods. Add transactional, side-effectful operations here."""
'''

PERMISSIONS_PY = '''from __future__ import annotations

from rest_framework.permissions import BasePermission
'''

ADMIN_PY = '''from __future__ import annotations

from django.contrib import admin  # noqa: F401
'''

TESTS_INIT = ''
TESTS_FACTORIES = '''from __future__ import annotations

import factory
'''

TESTS_MODELS = '''from __future__ import annotations

import pytest


@pytest.mark.django_db
def test_placeholder() -> None:
    assert True
'''

README_TPL = '''# {verbose}

Add a short description here.

## Endpoints
TBD

## Services
TBD
'''


def kebab(name: str) -> str:
    return name.replace("_", "-")


def class_case(name: str) -> str:
    return "".join(p.capitalize() for p in name.split("_"))


def verbose(name: str) -> str:
    return name.replace("_", " ").title()


# ── Settings & URL patching ──────────────────────────────────
def add_to_local_apps(name: str) -> None:
    path = ROOT / "config" / "settings" / "base.py"
    text = path.read_text(encoding="utf-8")
    entry = f'    "apps.{name}",'
    if entry in text:
        info(f'"apps.{name}" already in LOCAL_APPS')
        return
    pattern = r'(LOCAL_APPS\s*=\s*\[[^\]]*?)(\n\])'
    new = re.sub(pattern, rf'\1\n{entry}\2', text, count=1, flags=re.DOTALL)
    if new == text:
        err("Could not patch LOCAL_APPS — please add manually.")
        return
    path.write_text(new, encoding="utf-8")
    ok(f'Added "apps.{name}" to LOCAL_APPS')


def add_to_api_urls(name: str) -> None:
    path = ROOT / "api" / "v1" / "urls.py"
    text = path.read_text(encoding="utf-8")
    entry = f'    path("{kebab(name)}/", include("apps.{name}.urls")),'
    if entry in text:
        info(f"Route for {name} already in api/v1/urls.py")
        return
    pattern = r'(urlpatterns\s*=\s*\[[^\]]*?)(\n\])'
    new = re.sub(pattern, rf'\1\n{entry}\2', text, count=1, flags=re.DOTALL)
    if new == text:
        err("Could not patch api/v1/urls.py — please add include() manually.")
        return
    path.write_text(new, encoding="utf-8")
    ok(f'Mounted at /api/v1/{kebab(name)}/')


# ── Main ─────────────────────────────────────────────────────
def main() -> None:
    if len(sys.argv) < 2:
        err("Usage: python scripts/create_app.py <app_name>")
        sys.exit(2)

    name = sys.argv[1].strip().lower()
    if not re.match(r"^[a-z][a-z0-9_]{1,30}$", name):
        err("App name must be snake_case, start with a letter, ≤31 chars.")
        sys.exit(2)

    app_dir = ROOT / "apps" / name
    if app_dir.exists():
        err(f"apps/{name}/ already exists.")
        sys.exit(1)

    step(f"Creating apps/{name}/")
    (app_dir / "tests").mkdir(parents=True)
    (app_dir / "migrations").mkdir(parents=True)

    cls = class_case(name)
    verb = verbose(name)

    files: dict[Path, str] = {
        app_dir / "__init__.py": INIT_PY,
        app_dir / "apps.py": APPS_PY.format(class_name=cls, name=name, verbose=verb),
        app_dir / "models.py": MODELS_PY,
        app_dir / "serializers.py": SERIALIZERS_PY,
        app_dir / "views.py": VIEWS_PY.format(verbose=verb),
        app_dir / "urls.py": URLS_PY.format(name=name),
        app_dir / "services.py": SERVICES_PY.format(name=name, class_name=cls),
        app_dir / "permissions.py": PERMISSIONS_PY,
        app_dir / "admin.py": ADMIN_PY,
        app_dir / "README.md": README_TPL.format(verbose=verb),
        app_dir / "migrations" / "__init__.py": "",
        app_dir / "tests" / "__init__.py": TESTS_INIT,
        app_dir / "tests" / "factories.py": TESTS_FACTORIES,
        app_dir / "tests" / "test_models.py": TESTS_MODELS,
    }
    for path, content in files.items():
        path.write_text(content, encoding="utf-8")
    ok(f"Created {len(files)} files")

    add_to_local_apps(name)
    add_to_api_urls(name)

    step("Generating initial migrations (no models yet → likely empty)")
    manage("makemigrations", name)

    step("Done")
    ok(f"apps/{name}/ ready — start editing models.py")


if __name__ == "__main__":
    main()
