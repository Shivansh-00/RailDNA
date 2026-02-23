from __future__ import annotations

import functools
import hashlib
import json
from typing import Any, Callable

import redis

from app.core.config import get_settings

settings = get_settings()
redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def cache_response(ttl: int = 300) -> Callable:
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            key_payload = json.dumps({"fn": func.__name__, "args": str(args), "kwargs": kwargs}, default=str)
            cache_key = f"raildna:{hashlib.sha256(key_payload.encode()).hexdigest()}"
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            result = await func(*args, **kwargs)
            redis_client.setex(cache_key, ttl, json.dumps(result, default=str))
            return result

        return wrapper

    return decorator
