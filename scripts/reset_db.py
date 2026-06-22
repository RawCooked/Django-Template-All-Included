#!/usr/bin/env python
"""
Drop & recreate the database, then re-migrate.

* SQLite: removes the db.sqlite3 file (fast & total).
* PostgreSQL: uses ``flush --no-input`` + ``migrate``. To actually drop the DB,
  call your DBA tools or set ``--hard`` and ensure DATABASE_URL points to a
  destroyable DB (e.g. ``barebones_dev``).

Usage:
  python scripts/reset_db.py            # safe-ish (flush)
  python scripts/reset_db.py --hard     # drop SQLite file
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

from _common import ROOT, info, manage, ok, step, warn


def reset_sqlite() -> None:
    db_path = ROOT / "db.sqlite3"
    if db_path.exists():
        db_path.unlink()
        ok(f"Removed {db_path.name}")
    else:
        info("No SQLite file to remove")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--hard", action="store_true", help="Hard reset (drop SQLite file).")
    args = parser.parse_args()

    db_url = os.environ.get("DATABASE_URL", "")
    is_sqlite = db_url.startswith("sqlite") or "sqlite" in str(ROOT / "db.sqlite3")

    step("Resetting database")
    if args.hard and is_sqlite:
        reset_sqlite()
    else:
        warn("Flushing (no DROP). Use --hard for SQLite file removal.")
        manage("flush", "--no-input")

    manage("migrate", "--noinput")
    ok("Database ready")


if __name__ == "__main__":
    main()
