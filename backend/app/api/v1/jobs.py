from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.job import Job, JobSource, SavedJob
from app.models.user import User
from app.schemas.job import (
    JobCardResponse,
    JobDetailResponse,
    JobListResponse,
    JobSourceResponse,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def _serialize_job_card(job: Job, saved_ids: set[str]) -> JobCardResponse:
    return JobCardResponse(
        id=job.id,
        external_job_id=job.external_job_id,
        title=job.title,
        company_name=job.company.name if job.company else "Unknown Company",
        company_logo_url=job.company.logo_url if job.company else None,
        source_key=job.source.provider_key if job.source else "unknown",
        source_name=job.source.display_name if job.source else "Unknown Source",
        location=job.location,
        country=job.country,
        workplace_type=job.workplace_type,
        employment_type=job.employment_type,
        experience_level=job.experience_level,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        required_skills=job.required_skills or [],
        original_job_url=job.original_job_url,
        application_url=job.application_url,
        posted_at=job.posted_at,
        collected_at=job.collected_at,
        last_verified_at=job.last_verified_at,
        is_saved=job.id in saved_ids,
    )


@router.get("/sources", response_model=list[JobSourceResponse])
def list_job_sources(
    _current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[JobSourceResponse]:
    sources = db.query(JobSource).order_by(JobSource.provider_key.asc()).all()
    return [JobSourceResponse.model_validate(s) for s in sources]


@router.get("", response_model=JobListResponse)
def list_jobs(
    q: str | None = Query(default=None),
    company: str | None = Query(default=None),
    country: str | None = Query(default=None),
    location: str | None = Query(default=None),
    workplace_type: str | None = Query(default=None),
    employment_type: str | None = Query(default=None),
    experience_level: str | None = Query(default=None),
    source: str | None = Query(default=None),
    salary_min: int | None = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobListResponse:
    query = (
        db.query(Job)
        .options(joinedload(Job.company), joinedload(Job.source))
        .filter(Job.is_active.is_(True))
    )
    if q:
        pattern = f"%{q.strip()}%"
        query = query.filter(Job.title.ilike(pattern) | Job.description.ilike(pattern))
    if country:
        query = query.filter(Job.country.ilike(f"%{country.strip()}%"))
    if location:
        query = query.filter(Job.location.ilike(f"%{location.strip()}%"))
    if workplace_type:
        query = query.filter(Job.workplace_type == workplace_type.strip().lower())
    if employment_type:
        query = query.filter(Job.employment_type == employment_type.strip().lower())
    if experience_level:
        query = query.filter(Job.experience_level == experience_level.strip().lower())
    if salary_min is not None:
        query = query.filter(Job.salary_max >= salary_min)
    if company:
        query = query.join(Job.company).filter(Job.company.has(name=company.strip()))
    if source:
        query = query.join(Job.source).filter(JobSource.provider_key == source.strip().lower())

    total = query.count()
    jobs = (
        query.order_by(Job.posted_at.desc().nullslast(), Job.collected_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    saved_ids = {
        row[0]
        for row in db.query(SavedJob.job_id).filter(SavedJob.user_id == current_user.id).all()
    }
    return JobListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[_serialize_job_card(job, saved_ids) for job in jobs],
    )


@router.get("/{job_id}", response_model=JobDetailResponse)
def get_job_detail(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JobDetailResponse:
    job = (
        db.query(Job)
        .options(joinedload(Job.company), joinedload(Job.source))
        .filter(Job.id == job_id)
        .first()
    )
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    is_saved = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job.id)
        .first()
        is not None
    )
    base = _serialize_job_card(job, {job.id} if is_saved else set())
    return JobDetailResponse(
        **base.model_dump(),
        description=job.description,
        preferred_skills=job.preferred_skills or [],
        responsibilities=job.responsibilities or [],
        qualifications=job.qualifications or [],
        experience_requirements=job.experience_requirements,
    )


@router.post("/{job_id}/save", status_code=status.HTTP_201_CREATED)
def save_job(
    job_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str | bool]:
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    existing = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_id == job_id)
        .first()
    )
    if existing is None:
        db.add(SavedJob(user_id=current_user.id, job_id=job_id))
        db.commit()
    return {"job_id": job_id, "saved": True}
