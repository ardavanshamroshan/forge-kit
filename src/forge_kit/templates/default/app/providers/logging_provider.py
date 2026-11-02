from forge_runtime.providers import LoggingProvider

from config.settings import get_settings


class AppLoggingProvider(LoggingProvider):
    def __init__(self, application, config=None):
        settings = get_settings()
        super().__init__(
            application,
            config={
                "level": settings.logging.log_level,
                "format": settings.logging.log_format,
                "name": "app",
            },
        )
