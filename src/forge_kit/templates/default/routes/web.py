from typing import Annotated

from fastapi import APIRouter, Depends
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import get_settings
from database.connection import get_db
from database.redis import get_redis

router = APIRouter(tags=["health"])


@router.get("/")
async def root() -> dict[str, str]:
    settings = get_settings()
    return {
        "service": settings.app.app_name,
        "environment": settings.app.app_env,
    }


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/db")
async def health_db(db: Annotated[AsyncSession, Depends(get_db)]) -> dict[str, str]:
    await db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "up"}


@router.get("/health/redis")
async def health_redis(redis: Annotated[Redis, Depends(get_redis)]) -> dict[str, str]:
    await redis.ping()
    return {"status": "ok", "redis": "up"}
