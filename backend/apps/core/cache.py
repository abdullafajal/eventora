"""Versioned caching.

Every cached value belongs to a scope (for example "org:5"). Invalidating a scope just
gives it a new version, so all its old entries are ignored and expire on their own.
"""

import logging
import uuid
from collections.abc import Callable

from django.core.cache import cache
from django.db import transaction

logger = logging.getLogger(__name__)


def _version(scope: str) -> str:
    return str(cache.get_or_set(f"version:{scope}", lambda: uuid.uuid4().hex, timeout=None))


def cached[T](scope: str, name: str, timeout: int, build: Callable[[], T]) -> T:
    """Return the cached value, or build and store it. Cache failures never break a page."""
    if not isinstance(scope, str):
        raise TypeError("scope must be a string")
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if not isinstance(timeout, int) or isinstance(timeout, bool):
        raise TypeError("timeout must be an integer")
    if not callable(build):
        raise TypeError("build must be callable")

    try:
        key = f"{scope}:{_version(scope)}:{name}"
        value = cache.get(key)
    except Exception:
        logger.exception("Cache read failed scope=%s", scope)
        return build()
    if value is not None:
        return value

    value = build()
    if timeout > 0:
        try:
            cache.set(key, value, timeout)
        except Exception:
            logger.exception("Cache write failed scope=%s", scope)
    return value


def _bump(scope: str) -> None:
    try:
        cache.set(f"version:{scope}", uuid.uuid4().hex, timeout=None)
    except Exception:
        logger.exception("Cache invalidation failed scope=%s", scope)


def invalidate(scope: str) -> None:
    """Invalidate now and again after commit.

    The second bump covers a reader that cached old data between our write and commit.
    """
    if not isinstance(scope, str):
        raise TypeError("scope must be a string")

    _bump(scope)
    if transaction.get_connection().in_atomic_block:
        transaction.on_commit(lambda: _bump(scope))
