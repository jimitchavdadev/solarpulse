from functools import lru_cache
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_DEV_SECRET = "solarpulse-dev-secret-change-in-prod-32chars"


class Settings(BaseSettings):
    app_name: str = "SolarPulse Renewable Energy API"
    app_env: str = "development"
    secret_key: str = DEFAULT_DEV_SECRET
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    database_url: str = "sqlite+aiosqlite:///./solarpulse.db"
    cors_origins: str = "http://localhost:3103,http://127.0.0.1:3103"
    auto_seed_demo: bool = True

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def validate_production_secret(self) -> "Settings":
        if self.app_env.lower() == "production":
            if self.secret_key == DEFAULT_DEV_SECRET or len(self.secret_key) < 32:
                raise ValueError("SECRET_KEY must be a non-default string of at least 32 characters in production")
        return self

    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
