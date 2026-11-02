from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from forge_runtime.providers import FastAPIProvider

from config.settings import get_settings


class AppFastAPIProvider(FastAPIProvider):
    def __init__(self, application, config=None):
        settings = get_settings()

        @asynccontextmanager
        async def lifespan(app: FastAPI) -> AsyncIterator[None]:
            create_redis = application.make("redis_factory")
            app.state.redis = create_redis()
            try:
                yield
            finally:
                await app.state.redis.aclose()
                engine = application.make("db_engine")
                await engine.dispose()

        super().__init__(
            application,
            config={
                "title": settings.app.app_name,
                "version": "0.1.0",
                "debug": settings.app.app_debug,
                "lifespan": lifespan,
            },
        )
