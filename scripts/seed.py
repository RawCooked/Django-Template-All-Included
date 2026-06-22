#!/usr/bin/env python
"""
Seed minimal dev data: an admin + a couple regular users.

Idempotent: ``get_or_create`` everywhere.
"""

from __future__ import annotations

import os
import sys

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent))
django.setup()


def seed() -> None:
    from django.contrib.auth import get_user_model

    User = get_user_model()

    fixtures = [
        {"email": "admin@barebones.local", "password": "AdminPass!2026", "full_name": "Admin",
         "is_staff": True, "is_superuser": True, "is_verified": True, "role": "admin"},
        {"email": "staff@barebones.local", "password": "StaffPass!2026", "full_name": "Staff Member",
         "is_staff": True, "is_verified": True, "role": "staff"},
        {"email": "alice@barebones.local", "password": "AlicePass!2026", "full_name": "Alice Doe",
         "is_verified": True, "role": "user"},
        {"email": "bob@barebones.local", "password": "BobPass!2026", "full_name": "Bob Smith",
         "is_verified": False, "role": "user"},
    ]

    for data in fixtures:
        password = data.pop("password")
        user, created = User.objects.get_or_create(email=data["email"], defaults=data)
        if created:
            user.set_password(password)
            user.save()
            print(f"  + Created {user.email}")
        else:
            print(f"  · Existed  {user.email}")


if __name__ == "__main__":
    print("Seeding dev data…")
    seed()
    print("Done.")
