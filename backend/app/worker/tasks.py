from datetime import timedelta

from app.core.database import SessionLocal
from app.core.logging import logger
from app.models.base import utc_now
from app.models.job import Job, JobSource
from app.worker.celery_app import celery_app


@celery_app.task(name="app.worker.tasks.scheduled_job_sync")
def scheduled_job_sync() -> dict[str, int]:
    """Scheduled hook for Phase 3 authorized job-source ingestion adapters."""
    with SessionLocal() as db:
        enabled_count = db.query(JobSource).filter(JobSource.is_enabled.is_(True)).count()
    logger.info("Scheduled job sync heartbeat checked enabled_sources=%d", enabled_count)
    return {"enabled_sources": enabled_count}


@celery_app.task(name="app.worker.tasks.expire_stale_jobs")
def expire_stale_jobs(stale_days: int = 30) -> dict[str, int]:
    """Marks unverified or past-expiration jobs inactive."""
    now = utc_now()
    cutoff = now - timedelta(days=stale_days)
    with SessionLocal() as db:
        expired_query = db.query(Job).filter(
            Job.is_active.is_(True),
            (Job.expires_at < now) | (Job.last_verified_at < cutoff),
        )
        expired_count = expired_query.update({"is_active": False}, synchronize_session=False)
        db.commit()
    logger.info("Expired stale job listings count=%d", expired_count)
    return {"expired_count": expired_count}
