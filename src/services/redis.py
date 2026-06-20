import aioredis
from typing import Any, Optional

class RedisService:
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self.redis = None

    async def connect(self):
        self.redis = await aioredis.from_url(self.redis_url)

    async def disconnect(self):
        if self.redis:
            await self.redis.close()

    async def set(self, key: str, value: Any, expire: Optional[int] = None):
        await self.redis.set(key, value, ex=expire)

    async def get(self, key: str) -> Optional[str]:
        value = await self.redis.get(key)
        return value.decode('utf-8') if value else None

    async def delete(self, key: str):
        await self.redis.delete(key)

    async def exists(self, key: str) -> bool:
        return await self.redis.exists(key) > 0