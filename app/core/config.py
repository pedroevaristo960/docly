from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 🔐 Core
    DATABASE_URL: str
    DIRECT_URL: str | None = None
    SECRET_KEY: str = Field(min_length=32)

    # 🌍 Ambiente
    ENV: str = "development"

    # ⚙️ App
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24
    STORAGE_PATH: str = "./storage"

    # 🤖 AI APIs
    GEMINI_API_KEY: str | None = None
    OPENAI_API_KEY: str | None = None
    HF_TOKEN: str | None = None  # HuggingFace (alternative)

    # 🧠 Config do Pydantic
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

    # 🔍 Helpers úteis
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
    def DEBUG(self) -> bool:
        return not self.is_production


# ⚡ Singleton otimizado
@lru_cache
def get_settings() -> Settings:
    return Settings()