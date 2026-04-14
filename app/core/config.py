from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str
    SECRET_KEY: str

    ENV: str = "development"
    DEBUG: bool = False

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    STORAGE_PATH: str = "./storage"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()