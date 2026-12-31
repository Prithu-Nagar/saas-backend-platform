"""Celery application configuration."""

from __future__ import annotations

from celery import Celery  # type: ignore[import-untyped]

from app.core.config import settings

celery_app = Celery(
    "saas_backend",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)


@celery_app.task(name="tasks.send_email")
def send_email(to: str, subject: str, body: str) -> dict:
    """Send an email notification (mock implementation)."""
    # In production, integrate with an email provider (SendGrid, SES, etc.)
    return {"status": "sent", "to": to, "subject": subject}


@celery_app.task(name="tasks.scheduled_reminder")
def scheduled_reminder(user_id: int, message: str) -> dict:
    """Scheduled reminder task."""
    return {"status": "reminded", "user_id": user_id, "message": message}


@celery_app.task(name="tasks.export_data")
def export_data(org_id: int, export_type: str) -> dict:
    """Background data export."""
    return {"status": "exported", "org_id": org_id, "type": export_type}
