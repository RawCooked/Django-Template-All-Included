#!/usr/bin/env python
"""
Toggle DATABASE_URL in .env between SQLite and PostgreSQL.

Usage:
  python scripts/switch_db.py sqlite
  python scripts/switch_db.py postgres
"""

from __future__ import annotations

import re
import sys

from _common import ROOT, err, ok

SQLITE_URL = "sqlite:///db.sqlite3"
POSTGRES_URL = "postgres://postgres:postgres@localhost:5432/barebones"


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("sqlite", "postgres"):
        err("Usage: python scripts/switch_db.py [sqlite|postgres]")
        sys.exit(2)

    target = SQLITE_URL if sys.argv[1] == "sqlite" else POSTGRES_URL

    env_path = ROOT / ".env"
    if not env_path.exists():
        err(".env not found. Run python scripts/setup.py first.")
        sys.exit(1)

    text = env_path.read_text(encoding="utf-8")
    new = re.sub(r"^DATABASE_URL=.*$", f"DATABASE_URL={target}", text, flags=re.MULTILINE)
    env_path.write_text(new, encoding="utf-8")
    ok(f"DATABASE_URL → {target}")


if __name__ == "__main__":
    main()
