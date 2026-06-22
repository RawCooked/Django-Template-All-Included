"""
Cache helpers.

Today: uses Django's default cache (locmem in dev, anything in prod via env).
Tomorrow: swap to Redis by setting ``CACHES`` in settings — code below stays.

Namespacing rule: ALWAYS prefix keys with the app name. Helps debugging
and prevents collisions when projects share a Redis instance.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any, ParamSpec, TypeVar

from django.core.cache import cache as django_cache

P = ParamSpec("P")
R = TypeVar("R")

DEFAULT_TTL = 300  # 5 minutes


def make_key(namespace: str, *parts: Any) -> str:
    """Build a stable namespaced cache key. Example: make_key("users", user_id, "profile")."""
    return ":".join([namespace, *(str(p) for p in parts)])


def cached(
    key_fn: Callable[..., str],
    ttl: int = DEFAULT_TTL,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator caching a function's return value.

    ``key_fn`` receives the same args as the wrapped function and returns a string key.

    Example::

        @cached(lambda user_id: make_key("users", user_id, "stats"), ttl=60)
        def compute_user_stats(user_id: int) -> dict: ...
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            key = key_fn(*args, **kwargs)
            sentinel = object()
            cached_value = django_cache.get(key, sentinel)
            if cached_value is not sentinel:
                return cached_value  # type: ignore[return-value]
            result = func(*args, **kwargs)
            django_cache.set(key, result, ttl)
            return result

        return wrapper

    return decorator


def invalidate(*keys: str) -> None:
    """Drop one or more keys. Safe even if they don't exist."""
    django_cache.delete_many(keys)
