from forge_runtime.providers import RedisProvider

from config.settings import get_settings


class AppRedisProvider(RedisProvider):
    def __init__(self, application, config=None):
        super().__init__(
            application,
            config={
                "url": lambda: get_settings().redis.redis_url,
                "attach_to_app_state": False,
            },
        )
