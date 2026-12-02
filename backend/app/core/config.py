from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    gemini_api_key: str = ""
    gemini_model: str = "gemini-3.8-flash"
    translation_provider: str = "gemini"
    translation_timeout_seconds: float = 20.0
    translation_history_enabled: bool = True
    database_url: str = "sqlite:///./codeswitch.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_input_length: int = Field(default=5000, ge=1, le=50000)
    translation_rate_limit_per_minute: int = Field(default=10, ge=1)
    max_daily_translations: int = Field(default=200, ge=1)

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
