"""Redis cache layer for frequently accessed data."""

import json
from functools import wraps
from typing import Any, Callable

import redis.asyncio as aioredis

from backend.config import settings
from backend.core.logging import get_logger

logger = get_logger(__name__)

# Global Redis connection pool
_pool: aioredis.ConnectionPool | None = None


async def get_redis() -> aioredis.Redis:
    global _pool
    if _pool is None:
        _pool = aioredis.ConnectionPool.from_url(settings.redis_url, max_connections=10)
    return aioredis.Redis(connection_pool=_pool)


async def cache_get(key: str) -> Any | None:
    try:
        r = await get_redis()
        data = await r.get(key)
        if data:
            return json.loads(data)
    except Exception as e:
        logger.warning("cache_get_failed", key=key, error=str(e))
    return None


async def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    try:
        r = await get_redis()
        await r.setex(key, ttl, json.dumps(value, default=str))
    except Exception as e:
        logger.warning("cache_set_failed", key=key, error=str(e))


async def cache_delete(key: str) -> None:
    try:
        r = await get_redis()
        await r.delete(key)
    except Exception as e:
        logger.warning("cache_delete_failed", key=key, error=str(e))


async def cache_invalidate_pattern(pattern: str) -> None:
    try:
        r = await get_redis()
        cursor = 0
        while True:
            cursor, keys = await r.scan(cursor, match=pattern, count=100)
            if keys:
                await r.delete(*keys)
            if cursor == 0:
                break
    except Exception as e:
        logger.warning("cache_invalidate_failed", pattern=pattern, error=str(e))


def cached(ttl: int = 300, prefix: str = "cache"):
    """Decorator for caching async function results in Redis.

    Usage:
        @cached(ttl=600, prefix="digest")
        async def get_today_digest():
            ...
    """

    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Build cache key from function name + args
            key_parts = [prefix, func.__name__]
            for a in args:
                key_parts.append(str(a))
            for k, v in sorted(kwargs.items()):
                key_parts.append(f"{k}={v}")
            cache_key = ":".join(key_parts)

            cached_value = await cache_get(cache_key)
            if cached_value is not None:
                return cached_value

            result = await func(*args, **kwargs)
            if result is not None:
                await cache_set(cache_key, result, ttl)
            return result

        return wrapper

    return decorator
