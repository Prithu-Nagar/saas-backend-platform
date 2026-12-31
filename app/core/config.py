"""Application configuration."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Final

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _utcnow() -> datetime:
    """Return a timezone-naive UTC datetime.

    SQLAlchemy DateTime columns on PostgreSQL store naive datetimes.
    Using tz-aware values here would cause TypeError on comparison.
    """
    return datetime.now(UTC).replace(tzinfo=None)


# Known placeholder patterns that must never be used in production
_KNOWN_PLACEHOLDER_KEYS: Final[frozenset[str]] = frozenset(
    {
        "change-me",
        "change-me-in-production",
        "dev-secret-key",
        "development-secret-key",
        "your-secret-key-here",
    }
)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "SaaS Backend Platform"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True  # Default to True for local dev; production must set DEBUG=false with SECRET_KEY

    # Database URL - no hardcoded credentials in default; must be set via env in production/test
    DATABASE_URL: str = "postgresql+psycopg2://localhost:5432/saas_db_test"
    REDIS_URL: str = "redis://localhost:6379/0"

    # SECRET_KEY: MUST be set via environment variable in production
    SECRET_KEY: str = ""
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    @model_validator(mode="after")
    def _validate_security_settings(self) -> Settings:
        """Validate security-sensitive settings."""
        if not self.DEBUG:
            secret_lower = self.SECRET_KEY.lower()
            if secret_lower in _KNOWN_PLACEHOLDER_KEYS:
                raise ValueError("SECRET_KEY appears to be a known placeholder value")
            if "change" in secret_lower and "me" in secret_lower:
                raise ValueError("SECRET_KEY appears to be a placeholder")
            if not self.SECRET_KEY:
                raise ValueError("SECRET_KEY must be set in production mode")
            if len(self.SECRET_KEY) < 32:
                raise ValueError(
                    "SECRET_KEY must be at least 32 characters in production"
                )
        return self

    @classmethod
    def validate_for_production(cls, **kwargs) -> Settings:
        """Validate that settings are properly configured for production use."""
        if not kwargs.get("DEBUG", False):
            kwargs["DEBUG"] = False
            secret = kwargs.get("SECRET_KEY", "")
            secret_lower = secret.lower()
            if secret_lower in _KNOWN_PLACEHOLDER_KEYS:
                raise ValueError("SECRET_KEY appears to be a known placeholder value")
            if "change" in secret_lower and "me" in secret_lower:
                raise ValueError("SECRET_KEY appears to be a placeholder")
            if not secret:
                raise ValueError("SECRET_KEY must be set in production mode")
            if len(secret) < 32:
                raise ValueError(
                    "SECRET_KEY must be at least 32 characters in production"
                )
        return cls(**kwargs)


def get_settings(debug: bool = False) -> Settings:
    """Factory function to get settings with proper validation."""
    if not debug:
        Settings.validate_for_production(DEBUG=False)
    return Settings(DEBUG=debug)


settings = Settings()
