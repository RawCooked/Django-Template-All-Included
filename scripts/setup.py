#!/usr/bin/env python
"""
One-shot project setup. Idempotent — run as many times as you want.

Steps:
  1. Verify Python ≥ 3.12
  2. Install dependencies (pip install -e ".[dev,test]")
  3. Copy .env.example → .env if missing
  4. Generate SECRET_KEY if still placeholder
  5. Run migrations
  6. Create superuser (from ADMIN_EMAIL/ADMIN_PASSWORD env, non-interactive)
  7. Optional: seed dev data (pass --seed)
  8. Print next steps

Usage:
  python scripts/setup.py [--seed] [--no-install]
"""

from __future__ import annotations

import argparse
import re
import sys

from _common import PYTHON, ROOT, err, generate_secret_key, info, manage, ok, run, step


def check_python() -> None:
    if sys.version_info < (3, 12):
        err(f"Python ≥ 3.12 required. Found {sys.version}")
        sys.exit(1)
    ok(f"Python {sys.version_info.major}.{sys.version_info.minor} detected")


def install_deps() -> None:
    step("Installing dependencies")
    run([PYTHON, "-m", "pip", "install", "--upgrade", "pip"])
    run([PYTHON, "-m", "pip", "install", "-e", ".[dev,test]"])
    ok("Dependencies installed")


def setup_env() -> None:
    step("Configuring .env")
    env_file = ROOT / ".env"
    example = ROOT / ".env.example"
    if not env_file.exists():
        env_file.write_text(example.read_text(encoding="utf-8"), encoding="utf-8")
        ok(".env created")
    else:
        info(".env already exists")

    content = env_file.read_text(encoding="utf-8")
    if "change-me-in-production" in content or "SECRET_KEY=" in content and "change-me" in content:
        new_key = generate_secret_key()
        content = re.sub(r"SECRET_KEY=.*", f"SECRET_KEY={new_key}", content)
        env_file.write_text(content, encoding="utf-8")
        ok("SECRET_KEY generated")


# Local apps whose migrations must always be generated. `makemigrations` with
# no app labels silently SKIPS any app that lacks a migrations/ package, so we
# name them explicitly — otherwise their tables (e.g. users_user) are never
# created and later migrations that depend on the swappable user model crash.
LOCAL_APPS = ("users", "authentication", "common")


def run_migrations() -> None:
    step("Running migrations")
    manage("makemigrations", *LOCAL_APPS, "--noinput")
    manage("migrate", "--noinput")


def create_superuser() -> None:
    import os

    step("Ensuring superuser")
    email = os.environ.get("ADMIN_EMAIL", "admin@barebones.local")
    password = os.environ.get("ADMIN_PASSWORD", "ChangeMeNow!2026")

    # Inline Django script to create if missing
    script = (
        "import os, django; "
        "os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings.dev'); "
        "django.setup(); "
        "from django.contrib.auth import get_user_model; "
        "U=get_user_model(); "
        f"u,created=U.objects.get_or_create(email='{email}', defaults={{'is_staff':True,'is_superuser':True,'is_verified':True,'role':'admin'}}); "
        f"u.set_password('{password}') if created else None; "
        "u.save() if created else None; "
        "print('Created' if created else 'Existed')"
    )
    run([PYTHON, "-c", script])
    ok(f"Superuser ready → {email}")


def seed() -> None:
    step("Seeding dev data")
    run([PYTHON, "scripts/seed.py"])


def main() -> None:
    parser = argparse.ArgumentParser(description="Bare Bones setup")
    parser.add_argument("--no-install", action="store_true", help="Skip pip install")
    parser.add_argument("--seed", action="store_true", help="Load seed data")
    args = parser.parse_args()

    step("Bare Bones — setup")
    check_python()

    if not args.no_install:
        install_deps()

    setup_env()
    run_migrations()
    create_superuser()

    if args.seed:
        seed()

    step("Done")
    ok("Run dev server: python scripts/start.py  (or `just dev`)")
    ok("Admin:          http://localhost:8000/admin/")
    ok("Swagger:        http://localhost:8000/api/schema/swagger/")


if __name__ == "__main__":
    main()
