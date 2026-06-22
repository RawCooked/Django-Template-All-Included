#!/usr/bin/env python
"""Run the dev server. Wraps manage.py runserver."""

from __future__ import annotations

import sys

from _common import manage

if __name__ == "__main__":
    addr = sys.argv[1] if len(sys.argv) > 1 else "0.0.0.0:8000"
    manage("runserver", addr)
