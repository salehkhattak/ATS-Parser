from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.match import JobMatch
from app.models.resume import ResumeRecommendation
from app.models.user import User

matches_router = APIRouter(prefix="/matches", tags=["Job Matching"])
recommendations_router = APIRouter(prefix="/recommendations", tags=["Recommendations"])

DEFAULT_SCORING_WEIGHTS: dict[str, float] = {
    "required_skills": 0.30,
    "experience_relevance": 0.20,
    "technical_skills": 0.15,
    "education_and_qualifications": 0.10,
    "job_description_keywords": 0.10,
    "responsibilities_alignment": 0.10,
    "preferred_qualifications": 0.05,
}


@matches_router.get("/config")
def get_matching_config(_current_user: User = Depends(get_current_user)) -> dict:
    return {
        "default_weights": DEFAULT_SCORING_WEIGHTS,
        "disclaimer": (
            "Scores represent an estimated compatibility score between your resume and the "
            "job description, not the internal proprietary score of Greenhouse, Lever, or any ATS."
        ),
    }


@matches_router.get("")
def list_matches(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    rows = (
        db.query(JobMatch)
        .options(joinedload(JobMatch.explanation), joinedload(JobMatch.job))
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .all()
    )
    return [
        {
            "id": row.id,
            "resume_version_id": row.resume_version_id,
            "job_id": row.job_id,
            "job_title": row.job.title if row.job else None,
            "overall_score": float(row.overall_score),
            "dimension_scores": row.dimension_scores,
            "weights_used": row.weights_used,
            "created_at": row.created_at,
        }
        for row in rows
    ]


@matches_router.get("/{match_id}")
def get_match(
    match_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    row = (
        db.query(JobMatch)
        .options(joinedload(JobMatch.explanation), joinedload(JobMatch.job))
        .filter(JobMatch.id == match_id, JobMatch.user_id == current_user.id)
        .first()
    )
    if row is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found.")
    return {
        "id": row.id,
        "resume_version_id": row.resume_version_id,
        "job_id": row.job_id,
        "overall_score": float(row.overall_score),
        "dimension_scores": row.dimension_scores,
        "weights_used": row.weights_used,
        "explanation": {
            "matching_skills": row.explanation.matching_skills if row.explanation else [],
            "missing_skills": row.explanation.missing_skills if row.explanation else [],
            "relevant_experience": row.explanation.relevant_experience if row.explanation else [],
            "qualification_gaps": row.explanation.qualification_gaps if row.explanation else [],
            "missing_keywords": row.explanation.missing_keywords if row.explanation else [],
            "score_reasons": row.explanation.score_reasons if row.explanation else {},
            "recommendations": row.explanation.recommendations if row.explanation else [],
        },
        "created_at": row.created_at,
    }


@recommendations_router.get("")
def list_recommendations(
    resume_version_id: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[dict]:
    query = db.query(ResumeRecommendation).filter(
        ResumeRecommendation.user_id == current_user.id
    )
    if resume_version_id:
        query = query.filter(ResumeRecommendation.resume_version_id == resume_version_id)
    rows = query.order_by(ResumeRecommendation.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "resume_version_id": r.resume_version_id,
            "job_id": r.job_id,
            "category": r.category,
            "target_section": r.target_section,
            "original_text": r.original_text,
            "suggested_text": r.suggested_text,
            "rationale": r.rationale,
            "status": r.status,
            "created_at": r.created_at,
        }
        for r in rows
    ]
