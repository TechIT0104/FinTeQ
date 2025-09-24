import os
import json
import time
from typing import Any, Optional

try:
    import redis
except Exception:
    redis = None

class Cache:
    def __init__(self) -> None:
        self._mem: dict[str, tuple[float, Any]] = {}
        self._redis = None
        url = os.getenv("REDIS_URL")
        if url and redis is not None:
            try:
                self._redis = redis.from_url(url)
            except Exception:
                self._redis = None

    def get(self, key: str) -> Optional[Any]:
        if self._redis is not None:
            try:
                val = self._redis.get(key)
                if val is None:
                    return None
                return json.loads(val)
            except Exception:
                return None
        item = self._mem.get(key)
        if not item:
            return None
        exp, val = item
        if exp and exp < time.time():
            self._mem.pop(key, None)
            return None
        return val

    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        if self._redis is not None:
            try:
                self._redis.setex(key, ttl, json.dumps(value))
                return
            except Exception:
                pass
        self._mem[key] = (time.time() + ttl, value)

cache = Cache()
