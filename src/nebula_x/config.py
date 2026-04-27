"""Application configuration using Pydantic Settings.

All configuration is loaded from environment variables with sensible defaults
for local development. Use a .env file or export variables directly.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    Attributes:
        APP_NAME: Application display name.
        APP_VERSION: Semantic version string.
        DEBUG: Enable debug mode (colored logs, verbose errors).
        LOG_LEVEL: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL).
        DATABASE_URL: Async PostgreSQL connection string.
        REDIS_URL: Redis connection string for caching and Celery broker.
        CORS_ORIGINS: Comma-separated list of allowed CORS origins.
        CELERY_BROKER_URL: Celery broker connection string.
        CELERY_RESULT_BACKEND: Celery result backend connection string.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # --- Application ---
    APP_NAME: str = "nebula-x"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"

    # --- Database ---
    DATABASE_URL: str = "postgresql+asyncpg://nebula:nebula_secret@localhost:5432/nebula_x"

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- CORS ---
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:8000"

    # --- Celery (Phase 2) ---
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    @property
    def cors_origins_list(self) -> list[str]:
        """Parse CORS_ORIGINS string into a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Get cached application settings singleton.

    Returns:
        The application Settings instance, cached after first call.
    """
    return Settings()
