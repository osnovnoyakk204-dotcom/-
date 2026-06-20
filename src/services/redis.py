import logging
import aioredis
from typing import Any, Optional

logger = logging.getLogger(__name__)

class RedisService:
    def __init__(self, redis_url: str):
        self.redis_url = redis_url
        self.redis = None

    async def connect(self):
        try:
            self.redis = await aioredis.from_url(self.redis_url)
        except Exception as e:
            logger.error(f"Redis connection failed: {e}", exc_info=True)
            raise

    async def disconnect(self):
        if self.redis:
            try:
                await self.redis.close()
            except Exception as e:
                logger.warning(f"Redis disconnect error: {e}")

    async def set(self, key: str, value: Any, expire: Optional[int] = None):
        try:
            await self.redis.set(key, value, ex=expire)
        except Exception as e:
            logger.error(f"Redis SET failed for key '{key}': {e}")
            raise

    async def get(self, key: str) -> Optional[str]:
        try:
            value = await self.redis.get(key)
            return value.decode('utf-8') if value else None
        except Exception as e:
            logger.error(f"Redis GET failed for key '{key}': {e}")
            raise

    async def delete(self, key: str):
        try:
            await self.redis.delete(key)
        except Exception as e:
            logger.error(f"Redis DELETE failed for key '{key}': {e}")
            raise

    async def exists(self, key: str) -> bool:
        try:
            return await self.redis.exists(key) > 0
        except Exception as e:
            logger.error(f"Redis EXISTS failed for key '{key}': {e}")
            raise
