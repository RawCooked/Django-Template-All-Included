"""
Background task abstraction.

Why this exists
---------------
You should write your service code ONCE and not change it when you add Celery.

Today (no Celery): ``@task`` is a no-op. Calling ``my_task.delay(...)``
runs synchronously. ``my_task(...)`` works too.

Tomorrow (Celery installed + ``CELERY_BROKER_URL`` set): the decorator
becomes a real Celery ``shared_task``, ``.delay()`` enqueues it.

Caller pattern (works in both modes)::

    from core.tasks import task

    @task
    def send_welcome(user_id: int) -> None:
        ...

    # Always use .delay() — migrates seamlessly
    send_welcome.delay(user_id=42)
"""

from __future__ import annotations

import os
from collections.abc import Callable
from functools import wraps
from typing import Any, ParamSpec, TypeVar

import structlog

P = ParamSpec("P")
R = TypeVar("R")

logger = structlog.get_logger("barebones.tasks")

_CELERY_ENABLED = bool(os.getenv("CELERY_BROKER_URL"))


class _SyncTask:
    """Mimics Celery's task API but runs synchronously. Drop-in for dev."""

    def __init__(self, func: Callable[..., Any]) -> None:
        self._func = func
        wraps(func)(self)

    def __call__(self, *args: Any, **kwargs: Any) -> Any:
        return self._func(*args, **kwargs)

    def delay(self, *args: Any, **kwargs: Any) -> Any:
        """Synchronous execution. Returns the result directly."""
        logger.debug("task.sync_run", task=self._func.__name__)
        return self._func(*args, **kwargs)

    def apply_async(self, args: tuple[Any, ...] = (), kwargs: dict[str, Any] | None = None, **_: Any) -> Any:
        return self.delay(*args, **(kwargs or {}))


def task(func: Callable[P, R]) -> Any:
    """
    Universal decorator. Returns a ``_SyncTask`` today, a Celery ``shared_task``
    once Celery is wired up. Call ``.delay(...)`` from your application code.
    """
    if _CELERY_ENABLED:
        try:
            from celery import shared_task  # type: ignore[import-not-found]

            return shared_task(func)
        except ImportError:
            logger.warning("celery.not_installed_but_broker_set", task=func.__name__)
    return _SyncTask(func)
