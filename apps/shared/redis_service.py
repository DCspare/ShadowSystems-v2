# /apps/shared/redis_service.py

import os
from redis.asyncio import Redis
# Update imports to reference shared config and utils
from shared.config import settings
from shared.utils import get_masked_url
from typing import Optional

class RedisService:
    """
    Encapsulates Redis client operations and provides connection management.
    Ensures a single, robust connection for all Redis interactions.
    Moved to /apps/shared for access by Manager, Workers, etc.
    """
    def __init__(self):
        self.client: Optional[Redis] = None

    async def connect(self):
        """Establishes connection to Redis."""
        try:
            print(f"Connecting to Redis: {get_masked_url(settings.REDIS_URL)}")
            self.client = Redis.from_url(settings.REDIS_URL, decode_responses=True)
            if await self.client.ping():
                print("✅ Successfully connected to Redis.")
            else:
                print("⚠️ Redis ping failed. Connection might be unstable.")
                self.client = None
        except Exception as e:
            print(f"🔥 Redis connection failed: {e}")
            self.client = None

    async def disconnect(self):
        """Closes the Redis connection."""
        if self.client:
            await self.client.close()
            print("👋 Disconnected from Redis.")

# Global instance for easy import and reuse across services
redis_service = RedisService()