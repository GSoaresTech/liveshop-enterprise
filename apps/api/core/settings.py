from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ASYNC_DRIVER_PREFIX = "postgresql+asyncpg://"


class Settings(BaseSettings):
    """Configuração lida de variáveis de ambiente, com `.env` como apoio local."""

    model_config = SettingsConfigDict(env_file=("../../.env", ".env"), extra="ignore")

    database_url: str

    @field_validator("database_url")
    @classmethod
    def require_asyncpg_driver(cls, value: str) -> str:
        if not value.startswith(ASYNC_DRIVER_PREFIX):
            raise ValueError(f"DATABASE_URL must start with {ASYNC_DRIVER_PREFIX}")
        return value


@lru_cache
def get_settings() -> Settings:
    # Os valores vêm de DATABASE_URL, não de argumentos.
    return Settings()  # type: ignore[call-arg]
