"""FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.projects import router as projects_router
from app.core.config import settings

_KNOWN_PLACEHOLDER_KEYS = {
    "change-me",
    "change-me-in-production",
    "dev-secret-key",
    "development-secret-key",
    "your-secret-key-here",
}


def _validate_production_settings() -> None:
    """Validate security settings at startup in production mode."""
    if not settings.DEBUG:
        secret = settings.SECRET_KEY
        secret_lower = secret.lower()
        if secret_lower in _KNOWN_PLACEHOLDER_KEYS:
            raise RuntimeError("SECRET_KEY appears to be a known placeholder value")
        if "change" in secret_lower and "me" in secret_lower:
            raise RuntimeError("SECRET_KEY appears to be a placeholder")
        if not secret:
            raise RuntimeError("SECRET_KEY must be set in production mode")
        if len(secret) < 32:
            raise RuntimeError(
                "SECRET_KEY must be at least 32 characters in production"
            )


@asynccontextmanager
async def lifespan(app: FastAPI):
    _validate_production_settings()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Multi-tenant SaaS project-management backend",
    lifespan=lifespan,
)

# CORS — restrict origins in production via env
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS or ["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(projects_router, prefix="/api/v1", tags=["projects"])


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy", "version": settings.APP_VERSION}
