from pathlib import Path

from forge_runtime import Application

from app.providers.database_provider import DatabaseProvider
from app.providers.fastapi_provider import AppFastAPIProvider
from app.providers.logging_provider import AppLoggingProvider
from app.providers.redis_provider import AppRedisProvider
from app.providers.route_provider import RouteProvider

BASE_PATH = Path(__file__).resolve().parent.parent

application = Application(
    base_path=BASE_PATH,
    providers=[
        AppLoggingProvider,
        DatabaseProvider,
        AppRedisProvider,
        AppFastAPIProvider,
        RouteProvider,
    ],
)

app = application.fastapi
