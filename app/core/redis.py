"""Redis client and caching utilities."""

from __future__ import annotations

import json
from typing import Any

import redis

from app.core.config import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


def cache_get(key: str) -> Any | None:
    raw = redis_client.get(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return raw


def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    redis_client.setex(key, ttl, json.dumps(value, default=str))


def cache_delete(key: str) -> None:
    redis_client.delete(key)


def cache_delete_pattern(pattern: str) -> None:
    for key in redis_client.scan_iter(match=pattern):
        redis_client.delete(key)
