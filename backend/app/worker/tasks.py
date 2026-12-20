from datetime import timedelta

from app.core.database import SessionLocal
from app.core.logging import logger
from app.models.base import utc_now
from app.models.job import Job, JobSource
from app.worker.celery_app import celery_app


@celery_app.task(name="app.worker.tasks.scheduled_job_sync")
def scheduled_job_sync() -> dict[str, int]:
    """Import public employer listings from configured boards."""
    from app.services.job_ingestion import BOARDS, sync_board

    counts = {}
    for token in BOARDS:
        try:
            with SessionLocal() as db:
                counts[token] = sync_board(db, token)
                db.commit()
        except Exception:
            logger.exception("Job board sync failed for %s", token)
    return counts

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
