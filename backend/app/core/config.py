from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SolarPulse Renewable Energy API"
    secret_key: str = "solarpulse-dev-secret-change-in-prod-32chars"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    database_url: str = "sqlite+aiosqlite:///./solarpulse.db"
    auto_seed_demo: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
