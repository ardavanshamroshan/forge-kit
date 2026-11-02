from collections.abc import AsyncGenerator

from fastapi import Request
from redis.asyncio import Redis

from config.settings import get_settings


def create_redis() -> Redis:
    settings = get_settings()
    return Redis.from_url(settings.redis.redis_url, decode_responses=True)


async def get_redis(request: Request) -> AsyncGenerator[Redis, None]:
    yield request.app.state.redis
