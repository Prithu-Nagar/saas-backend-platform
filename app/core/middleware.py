"""Security middleware: CORS, rate limiting."""

from __future__ import annotations

from slowapi import Limiter  # type: ignore[import-not-found]
from slowapi.util import get_remote_address  # type: ignore[import-not-found]

limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])
