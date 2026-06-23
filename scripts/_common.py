"""Shared helpers for all scripts. Keep import-free of Django to allow pre-install use."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PYTHON = sys.executable

# The scripts print Unicode (box-drawing, ✓, ▸). On Windows the default console
# encoding is cp1252, which raises UnicodeEncodeError as soon as output is piped
# or redirected. Force UTF-8 so setup runs seamlessly in any terminal.
for _stream in (sys.stdout, sys.stderr):
    reconfigure = getattr(_stream, "reconfigure", None)
    if reconfigure is not None:
        reconfigure(encoding="utf-8", errors="replace")


# ── Pretty printing ──────────────────────────────────────────
def info(msg: str) -> None:
    print(f"\033[1;34m▸\033[0m {msg}")


def ok(msg: str) -> None:
    print(f"\033[1;32m✓\033[0m {msg}")


def warn(msg: str) -> None:
    print(f"\033[1;33m!\033[0m {msg}")


def err(msg: str) -> None:
    print(f"\033[1;31m✗\033[0m {msg}", file=sys.stderr)


def step(title: str) -> None:
    print(f"\n\033[1;36m── {title} ──────────────────────────────────────\033[0m")


# ── Shell ────────────────────────────────────────────────────
def run(cmd: list[str], *, check: bool = True, env: dict[str, str] | None = None) -> int:
    """Run a subprocess and stream output."""
    info(" ".join(cmd))
    full_env = {**os.environ, **(env or {})}
    proc = subprocess.run(cmd, check=False, env=full_env, cwd=ROOT)  # noqa: S603
    if check and proc.returncode != 0:
        err(f"Command failed (exit {proc.returncode}): {' '.join(cmd)}")
        sys.exit(proc.returncode)
    return proc.returncode


def manage(*args: str, settings: str | None = None) -> int:
    """Invoke manage.py with optional settings override."""
    env = {"DJANGO_SETTINGS_MODULE": settings} if settings else None
    return run([PYTHON, "manage.py", *args], env=env)


def which(cmd: str) -> str | None:
    return shutil.which(cmd)


# ── Env file ────────────────────────────────────────────────
def ensure_env() -> Path:
    """Copy .env.example → .env if missing. Returns path to .env."""
    env_file = ROOT / ".env"
    example = ROOT / ".env.example"
    if not env_file.exists() and example.exists():
        shutil.copyfile(example, env_file)
        ok(".env created from .env.example")
    return env_file


def generate_secret_key() -> str:
    import secrets

    return secrets.token_urlsafe(64)
