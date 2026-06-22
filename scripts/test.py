#!/usr/bin/env python
"""Run pytest with coverage. Forwards extra args to pytest."""

from __future__ import annotations

import sys

from _common import PYTHON, run, step

if __name__ == "__main__":
    extra = sys.argv[1:]
    step("pytest")
    run([PYTHON, "-m", "pytest", *extra])
