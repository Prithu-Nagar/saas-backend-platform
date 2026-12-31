"""Time utilities for timestamp consistency."""

from __future__ import annotations

from datetime import UTC, datetime


def _utcnow() -> datetime:
    """Return naive UTC datetime for PostgreSQL compatibility.

    This helper provides timezone-naive datetime objects that are
    compatible with PostgreSQL TIMESTAMP columns while avoiding the
    deprecated datetime.utcnow() method.
    """
    return datetime.now(UTC).replace(tzinfo=None)
