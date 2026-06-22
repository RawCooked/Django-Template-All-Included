# Scripts cheatsheet

All scripts live in `scripts/` and ship with `.bat`/`.sh` wrappers + `just` recipes.

| Script | What | Wrappers |
|---|---|---|
| `setup.py` | Full project setup (idempotent) | `setup.bat`, `setup.sh`, `just setup` |
| `start.py [addr]` | Dev server | `start.bat`, `start.sh`, `just dev` |
| `create_app.py <name>` | Scaffold a new app under `apps/` | `just app <name>` |
| `reset_db.py [--hard]` | Flush DB (`--hard` deletes SQLite file) | `reset_db.bat`, `reset_db.sh`, `just reset-db` |
| `seed.py` | Insert dev users | `just seed` |
| `switch_db.py [sqlite\|postgres]` | Toggle `DATABASE_URL` in `.env` | `just db-sqlite`, `just db-postgres` |
| `lint.py` | ruff + mypy + bandit | `just lint` |
| `test.py [pytest args]` | pytest with coverage | `just test` |

## just (recommended)

Install once: <https://github.com/casey/just>

```bash
just              # list recipes
just setup        # full setup
just dev          # runserver
just test         # pytest
just lint         # ruff + mypy + bandit
just fmt          # format codebase
just app blog     # scaffold blog app
just migrate      # makemigrations + migrate
just reset-db     # drop & re-migrate
just superuser    # create superuser interactively
just check-deploy # Django prod safety check
```

## CI-friendly invocation

All scripts work non-interactively:

- `setup.py` reads `ADMIN_EMAIL` / `ADMIN_PASSWORD` from env.
- `test.py` exits non-zero on failure; coverage threshold enforced via
  `pyproject.toml` (`--cov-fail-under=70`).

## Adding your own

Drop a Python file in `scripts/`, import helpers from `scripts/_common.py`,
follow the existing pattern (argparse, structured output). Add a `just` recipe
mapping if it deserves one.
