import re

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.job import Company, Job, JobSource, SavedJob
from app.models.resume import Resume, ResumeVersion
from app.models.user import User
from app.schemas.job import (
    JobCardResponse,
    JobDetailResponse,
    JobListResponse,
    JobSourceResponse,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def _contains_term(text: str, term: str) -> bool:
    return bool(re.search(r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)", text.lower()))


def _resume_preferences(db: Session, user: User) -> tuple[list[str], list[str]]:
    resume = (
        db.query(Resume).filter(Resume.user_id == user.id)
        .order_by(Resume.is_primary.desc(), Resume.updated_at.desc()).first()
    )
    skills: list[str] = []
    roles = list(user.profile.target_roles or []) if user.profile else []
    if resume:
        version = db.query(ResumeVersion).filter(
            ResumeVersion.resume_id == resume.id, ResumeVersion.id == resume.current_version_id
        ).first()
        if version:
            profile = version.structured_profile or {}
            skills = list(dict.fromkeys(
                str(s).strip() for s in (profile.get("technical_skills", [])
                + profile.get("skills", []) + profile.get("tools_and_technologies", []))
                if isinstance(s, str) and len(s.strip()) >= 2
            ))
            roles += [e["title"] for e in profile.get("work_experience", [])
                      if isinstance(e, dict) and e.get("title")]
    return skills, roles


def _skill_pattern(skills: list[str]) -> re.Pattern | None:
    terms = sorted(set(s.lower() for s in skills), key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, terms)) + r")(?!\w)") if terms else None


def _rank_job(job: Job, skills: list[str], roles: list[str], pattern=None) -> tuple[float, list[str]]:
    title = job.title.lower()
    body = title + " " + (job.description or "").lower()
    pattern = pattern or _skill_pattern(skills)
    found = {m.group() for m in pattern.finditer(body)} if pattern else set()
    matched = [s for s in skills if s.lower() in found]
    ignored = {"senior", "junior", "lead", "staff", "the", "of", "and", "intern"}
    title_words = set(re.findall(r"\w+", title)) - ignored
    role_overlap = max((len(title_words & (set(re.findall(r"\w+", r.lower())) - ignored))
                        / max(1, len(set(re.findall(r"\w+", r.lower())) - ignored))
                        for r in roles), default=0)
    score = min(100, round(60 * min(1, len(matched) / 4) + 40 * role_overlap))
    return score, matched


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
    recommended: bool = Query(default=False),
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
        for word in q.split():
            pattern = "%" + word.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
            query = query.filter(Job.title.ilike(pattern, escape="\\") |
                                 Job.description.ilike(pattern, escape="\\") |
                                 Job.company.has(Company.name.ilike(pattern, escape="\\")))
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
        query = query.filter(Job.company.has(name=company.strip()))
    if source:
        query = query.join(Job.source).filter(JobSource.provider_key == source.strip().lower())

    saved_ids = {
        row[0] for row in db.query(SavedJob.job_id).filter(SavedJob.user_id == current_user.id).all()
    }
    if recommended:
        skills, roles = _resume_preferences(db, current_user)
        pattern = _skill_pattern(skills)
        ranked = []
        for job in query.order_by(Job.collected_at.desc(), Job.id).all():
            score, matched = _rank_job(job, skills, roles, pattern)
            if score > 0:
                ranked.append((score, matched, job))
        ranked.sort(key=lambda item: item[0], reverse=True)
        total = len(ranked)
        items = []
        for score, matched, job in ranked[(page - 1) * page_size:page * page_size]:
            card = _serialize_job_card(job, saved_ids)
            card.estimated_match_score = score
            card.matched_skills = matched
            items.append(card)
        return JobListResponse(total=total, page=page, page_size=page_size, items=items)

    total = query.count()
    jobs = (
        query.order_by(Job.posted_at.desc().nullslast(), Job.collected_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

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
