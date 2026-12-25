from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Core
    DATABASE_URL: str
    DIRECT_URL: str | None = None
    SECRET_KEY: str = Field(min_length=32)

    # Ambiente: development | production | test
    ENV: str = "development"
    SQL_ECHO: bool = False

    # App
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    CORS_ORIGINS: str = "*"  # lista separada por vírgulas

    # Ficheiros
    STORAGE_PATH: str = "./storage"
    MAX_UPLOAD_MB: int = Field(10, ge=1)

    # IA
    OPENAI_API_KEY: str | None = None
    OPENAI_MODEL: str = "gpt-4.1-mini"
    HF_TOKEN: str | None = None  # necessário apenas para model_type="qwen"
    AI_BASE_URL: str | None = None  # endpoint compatível com OpenAI (opcional)
    AI_REVIEW_THRESHOLD: float = Field(0.8, ge=0, le=1)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def is_production(self) -> bool:
        return self.ENV == "production"

    @property
    def is_development(self) -> bool:
        return self.ENV == "development"

    @property
    def is_test(self) -> bool:
        return self.ENV == "test"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_MB * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
