"""
Structured logging.

* In dev: human-readable, colored, console output.
* In prod: JSON lines, parsable by Loki/Datadog/Sentry.

Use anywhere::

    import structlog
    logger = structlog.get_logger("barebones.users")
    logger.info("user.registered", user_id=user.id, email=user.email)

``structlog.contextvars`` carries the request_id automatically (see
``common.middleware.RequestIDMiddleware``) so every log line during a request
is correlated.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

import structlog


# ─────────────────────────────────────────────────────────────────────────────
# stdlib logging formatters — used by Django's LOGGING dict
# ─────────────────────────────────────────────────────────────────────────────
class _StructlogFormatter(logging.Formatter):
    """Base — stdlib loggers go through structlog's pipeline too."""

    processor: Any  # set by subclasses

    def format(self, record: logging.LogRecord) -> str:
        event_dict: dict[str, Any] = {
            "event": record.getMessage(),
            "level": record.levelname.lower(),
            "logger": record.name,
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S%z"),
        }
        if record.exc_info:
            event_dict["exception"] = self.formatException(record.exc_info)
        # Merge extras passed via logger.info("...", extra={...})
        for key, val in record.__dict__.items():
            if key not in {
                "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
                "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
                "created", "msecs", "relativeCreated", "thread", "threadName",
                "processName", "process", "message", "taskName",
            }:
                event_dict[key] = val
        return self.processor(None, record.levelname.lower(), event_dict)


class JSONFormatter(_StructlogFormatter):
    """Production formatter — JSON lines."""

    processor = structlog.processors.JSONRenderer()


class PlainFormatter(_StructlogFormatter):
    """Dev formatter — human-readable key=value."""

    processor = structlog.dev.ConsoleRenderer(colors=True)


# ─────────────────────────────────────────────────────────────────────────────
# structlog global config
# ─────────────────────────────────────────────────────────────────────────────
def configure_structlog(*, json_logs: bool = False, level: str = "INFO") -> None:
    """
    Call once at startup (see config/__init__.py or AppConfig.ready).
    Safe to call multiple times — structlog config is idempotent.
    """
    timestamper = structlog.processors.TimeStamper(fmt="iso")

    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        timestamper,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]

    renderer = (
        structlog.processors.JSONRenderer()
        if json_logs
        else structlog.dev.ConsoleRenderer(colors=sys.stderr.isatty())
    )

    structlog.configure(
        processors=[*shared_processors, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(getattr(logging, level.upper(), logging.INFO)),
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
