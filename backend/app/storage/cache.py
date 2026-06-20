from __future__ import annotations

import json
from typing import Any

from redis.asyncio import Redis

from app.core.logging import get_logger
from app.core.settings import settings


logger = get_logger(__name__)


class RedisCache:
    def __init__(self) -> None:
        self._client: Redis | None = None
        self._enabled = True

    async def get_client(self) -> Redis | None:
        if not self._enabled:
            return None
        if self._client is None:
            try:
                self._client = Redis.from_url(settings.redis_url, decode_responses=True, protocol=2)
                await self._client.ping()
            except Exception as exc:
                logger.warning("Redis unavailable, switching to stateless mode: %s", exc)
                self._enabled = False
                self._client = None
        return self._client

    async def set_json(self, key: str, value: Any, ttl_seconds: int = 7200) -> None:
        client = await self.get_client()
        if client is None:
            return
        await client.set(key, json.dumps(value, ensure_ascii=False), ex=ttl_seconds)

    async def get_json(self, key: str) -> Any | None:
        client = await self.get_client()
        if client is None:
            return None
        value = await client.get(key)
        if value is None:
            return None
        return json.loads(value)
