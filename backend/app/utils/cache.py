"""Redis cache utilities."""

import json
from typing import Any, Optional

import redis.asyncio as redis

from app.config import get_settings

settings = get_settings()

_redis_client: Optional[redis.Redis] = None


async def get_redis() -> redis.Redis:
    """Get or create Redis client."""
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
    return _redis_client


async def cache_get(key: str) -> Optional[Any]:
    """Get a value from Redis cache."""
    r = await get_redis()
    value = await r.get(key)
    if value:
        return json.loads(value)
    return None


async def cache_set(key: str, value: Any, ttl: int | None = None) -> None:
    """Set a value in Redis cache."""
    r = await get_redis()
    ttl = ttl or settings.REDIS_CACHE_TTL
    await r.setex(key, ttl, json.dumps(value, default=str))


async def cache_delete(key: str) -> None:
    """Delete a cache key."""
    r = await get_redis()
    await r.delete(key)


async def cache_invalidate_pattern(pattern: str) -> None:
    """Invalidate all keys matching a pattern."""
    r = await get_redis()
    async for key in r.scan_iter(match=pattern):
        await r.delete(key)


async def close_redis() -> None:
    """Close Redis connection."""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None
