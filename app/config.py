from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_name: str = "FastAPI Posts API"
    environment: str = "development"
    database_url: str = "sqlite:///./fastapi_posts.db"
    secret_key: str = "change-this-development-secret-before-deployment"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
