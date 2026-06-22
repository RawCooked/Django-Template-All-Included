#!/usr/bin/env python
"""Run ruff (lint + format check), mypy, and bandit in one shot."""

from __future__ import annotations

from _common import PYTHON, ok, run, step

if __name__ == "__main__":
    step("ruff (lint)")
    run([PYTHON, "-m", "ruff", "check", "."])
    step("ruff (format)")
    run([PYTHON, "-m", "ruff", "format", "--check", "."])
    step("mypy")
    run([PYTHON, "-m", "mypy", "apps", "common", "core", "config"], check=False)
    step("bandit")
    run([PYTHON, "-m", "bandit", "-q", "-r", "apps", "common", "core"], check=False)
    ok("All checks done")
