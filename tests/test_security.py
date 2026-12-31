"""Security regression tests for SaaS Backend Platform."""

from __future__ import annotations

from datetime import UTC, datetime

from app.core.config import Settings


def test_database_default_has_no_embedded_credentials() -> None:
    """Default DATABASE_URL must not contain embedded passwords."""
    default_url = Settings.model_fields["DATABASE_URL"].default
    assert "saaspassword" not in default_url
    assert "urlspassword" not in default_url


def test_secret_key_is_not_a_placeholder() -> None:
    """Default SECRET_KEY must not be an obvious placeholder."""
    settings = Settings()
    default_key = Settings.model_fields["SECRET_KEY"].default
    assert default_key == ""
    assert settings.SECRET_KEY != "change-me-in-production"


def test_secret_key_default_empty_forces_env() -> None:
    """Empty SECRET_KEY default forces environment variable configuration."""
    settings = Settings()
    assert settings.SECRET_KEY == ""

    # Production mode rejects empty SECRET_KEY
    import pytest
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        Settings(DEBUG=False, SECRET_KEY="")


def test_datetime_utcnow_not_used_in_models() -> None:
    """datetime.utcnow must not be used in model definitions."""
    import inspect

    import app.models.organization
    import app.models.project
    import app.models.task
    import app.models.user

    for module in (
        app.models.project,
        app.models.user,
        app.models.organization,
        app.models.task,
    ):
        source = inspect.getsource(module)
        assert "datetime.utcnow" not in source, (
            f"{module.__name__} still uses deprecated datetime.utcnow"
        )


def test_utcnow_helper_returns_naive_datetime() -> None:
    """_utcnow helper returns naive datetime for PostgreSQL compatibility."""
    from app.core.time import _utcnow

    result = _utcnow()
    assert result.tzinfo is None
    now_naive = datetime.now(UTC).replace(tzinfo=None)
    assert abs((now_naive - result).total_seconds()) < 5


def test_database_url_not_hardcoded_with_credentials_in_env_example() -> None:
    """.env.example must not contain credentials in DATABASE_URL."""
    with open(".env.example") as f:
        content = f.read()

    assert "saaspassword" not in content
    assert "urlspassword" not in content
