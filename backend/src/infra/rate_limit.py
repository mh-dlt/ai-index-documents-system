"""Small rate limiter for impression/click endpoints.

Uses Redis when it is available (shared across workers) and falls back
to an in-process sliding window, which is enough for a single-node
deployment and for tests.
"""

from __future__ import annotations

import logging
import time
from collections import defaultdict, deque

from src.infra.context.app_context import AppContext

logger = logging.getLogger(__name__)


class RateLimiter:
    def __init__(self, namespace: str):
        self.namespace = namespace
        self._windows: dict[str, deque[float]] = defaultdict(
            deque
        )

    def _redis_key(self, key: str) -> str:
        return f"rate:{self.namespace}:{key}"

    def allow(
        self, key: str, limit: int, window_seconds: int = 60
    ) -> bool:
        if limit <= 0:
            return False

        client = AppContext.cache_client
        if client is not None:
            try:
                return self._allow_redis(
                    client.client, key, limit, window_seconds
                )
            except Exception as exc:  # noqa: BLE001 - isolation boundary
                # Never fail a request because the limiter is down.
                logger.debug(
                    "redis rate limiter unavailable: %s", exc
                )
        return self._allow_local(
            key, limit, window_seconds
        )

    def _allow_redis(
        self, redis, key: str, limit: int, window: int
    ) -> bool:
        redis_key = self._redis_key(key)
        current = redis.incr(redis_key)
        if current == 1:
            redis.expire(redis_key, window)
        return int(current) <= limit

    def _allow_local(
        self, key: str, limit: int, window: int
    ) -> bool:
        now = time.monotonic()
        window_start = now - window
        bucket = self._windows[key]
        while bucket and bucket[0] < window_start:
            bucket.popleft()
        if len(bucket) >= limit:
            return False
        bucket.append(now)
        return True

    def reset(self) -> None:
        self._windows.clear()
