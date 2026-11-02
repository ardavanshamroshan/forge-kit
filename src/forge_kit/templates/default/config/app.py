from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT = Path(__file__).resolve().parents[1]


class AppConfig(BaseSettings):
    app_name: str = Field(default="{{PROJECT_TITLE}}")
    app_env: str = Field(default="local")
    app_debug: bool = Field(default=False)

    model_config = SettingsConfigDict(
        env_file=_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )
