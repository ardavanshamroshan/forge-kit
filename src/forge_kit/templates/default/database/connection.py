from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from config.settings import get_settings

engine: AsyncEngine | None = None
SessionLocal: async_sessionmaker[AsyncSession] | None = None


def configure(
    *,
    engine_obj: AsyncEngine | None = None,
    session_factory: async_sessionmaker[AsyncSession] | None = None,
    url: str | None = None,
) -> None:
    global engine, SessionLocal
    if engine_obj is not None and session_factory is not None:
        engine = engine_obj
        SessionLocal = session_factory
        return
    settings = get_settings()
    engine = create_async_engine(url or settings.database.database_url, pool_pre_ping=True)
    SessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        autoflush=False,
        expire_on_commit=False,
    )


def _ensure() -> async_sessionmaker[AsyncSession]:
    if SessionLocal is None:
        configure()
    assert SessionLocal is not None
    return SessionLocal


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    factory = _ensure()
    async with factory() as session:
        yield session
