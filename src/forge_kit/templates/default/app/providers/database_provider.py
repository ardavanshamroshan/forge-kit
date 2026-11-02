from forge_runtime.providers import SQLAlchemyProvider

from config.settings import get_settings


class DatabaseProvider(SQLAlchemyProvider):
    def __init__(self, application, config=None):
        super().__init__(
            application,
            config={
                "url": lambda: get_settings().database.database_url,
            },
        )

    def boot(self) -> None:
        from database import connection as db

        db.configure(
            engine_obj=self.app.make("db_engine"),
            session_factory=self.app.make("db_session_factory"),
        )
