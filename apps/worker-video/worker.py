# /apps/worker-video/worker.py

import os
import asyncio
from dotenv import load_dotenv
from redis.asyncio import Redis

# This import tests our shared volume mount
from shared.schemas import HealthCheck

# Load environment variables from .env file
load_dotenv()

async def main():
    """Main loop for the worker."""
    print("🔧 Video worker is starting...")
    redis_client = None
    try:
        redis_url = os.getenv("REDIS_URL")
        if not redis_url:
            raise ValueError("REDIS_URL is not set in the .env file.")
            
        redis_client = Redis.from_url(redis_url, decode_responses=True)
        if await redis_client.ping():
            print("✅ Worker successfully connected to Redis.")
        else:
            print("⚠️ Worker could not connect to Redis.")

    except Exception as e:
        print(f"🔥 An error occurred during worker initialization: {e}")
        return # Exit if we can't connect

    # Test the shared import
    health = HealthCheck(service="worker-video")
    print(f"Shared schema test: {health.model_dump_json()}")
    
    print("✅ Video worker is online and listening for tasks.")
    
    # In the future, this is where we will listen for tasks from Redis
    while True:
        await asyncio.sleep(60) # Keep the worker alive

if __name__ == "__main__":
    asyncio.run(main())