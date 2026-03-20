from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "dev"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    max_file_size_mb: int = 25
    job_ttl_seconds: int = 3600

    redis_url: str = "redis://localhost:6379/0"

    storage_root: str = "./storage"


settings = Settings()
