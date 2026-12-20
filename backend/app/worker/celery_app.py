from celery import Celery
from celery.schedules import crontab

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "talentlens_worker",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    beat_schedule={
        "refresh-authorized-job-sources-every-4h": {
            "task": "app.worker.tasks.scheduled_job_sync",
            "schedule": crontab(minute=0, hour="*/4"),
        },
        "expire-stale-jobs-daily": {
            "task": "app.worker.tasks.expire_stale_jobs",
            "schedule": crontab(minute=30, hour=2),
        },
    },
)
