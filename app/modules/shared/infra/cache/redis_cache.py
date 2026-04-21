import json
import os
from typing import Any

from redis import Redis


class RedisCache:
    def __init__(self):
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.client = Redis.from_url(redis_url, decode_responses=True)

    def get(self, key: str) -> Any | None:
        value = self.client.get(key)
        if value:
            return json.loads(value)
        return None

    def set(self, key: str, value: Any, ttl: int = 1800) -> None:
        self.client.set(key, json.dumps(value), ex=ttl)

    def delete(self, key: str) -> None:
        self.client.delete(key)

    def exists(self, key: str) -> bool:
        return bool(self.client.exists(key))
