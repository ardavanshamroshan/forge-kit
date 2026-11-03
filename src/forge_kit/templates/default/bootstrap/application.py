from pathlib import Path

from forge_runtime import (
    AccessServiceProvider,
    Application,
    EventBusServiceProvider,
    engine_shutdown,
    redis_shutdown,
    redis_startup,
)
from forge_runtime.providers import (
    FastAPIServiceProvider,
    LoggingServiceProvider,
    RedisServiceProvider,
    SQLAlchemyServiceProvider,
)

from app.providers.route_service_provider import RouteServiceProvider
from config.settings import get_settings

BASE_PATH = Path(__file__).resolve().parent.parent


def _logging_config() -> dict:
    settings = get_settings().logging
    return {
        "level": settings.log_level,
        "format": settings.log_format,
        "name": "app",
    }


def _configure_database(app: Application) -> None:
    from database import connection as db

    db.configure(
        engine_obj=app.make("db_engine"),
        session_factory=app.make("db_session_factory"),
    )


def _fastapi_config() -> dict:
    settings = get_settings().app
    return {
        "title": settings.app_name,
        "version": "0.1.0",
        "debug": settings.app_debug,
        "on_startup": [redis_startup()],
        "on_shutdown": [redis_shutdown(), engine_shutdown()],
    }


application = Application(
    base_path=BASE_PATH,
    providers=[
        (LoggingServiceProvider, _logging_config),
        EventBusServiceProvider,
        (
            AccessServiceProvider,
            {
                # App registers policies / before / ability_resolver as needed:
                # "policies": {...},
                # "before": super_admin,
                # "ability_resolver": PermissionRepository(),
            },
        ),
        (
            SQLAlchemyServiceProvider,
            {
                "url": lambda: get_settings().database.database_url,
                "soft_deletes": True,
                "on_boot": _configure_database,
            },
        ),
        (
            RedisServiceProvider,
            {
                "url": lambda: get_settings().redis.redis_url,
                "attach_to_app_state": False,
            },
        ),
        (FastAPIServiceProvider, _fastapi_config),
        RouteServiceProvider,
    ],
)

app = application.fastapi
