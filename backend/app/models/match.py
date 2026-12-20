from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import DateTime, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, JSONVariant, UUIDPrimaryKeyMixin, utc_now

if TYPE_CHECKING:
    from app.models.job import Job
    from app.models.resume import ResumeVersion
    from app.models.user import User


class JobMatch(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "job_matches"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    resume_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("resume_versions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    overall_score: Mapped[float] = mapped_column(Numeric(5, 2), index=True, nullable=False)
    dimension_scores: Mapped[dict[str, float]] = mapped_column(
        JSONVariant, default=dict, nullable=False
    )
    weights_used: Mapped[dict[str, float]] = mapped_column(
        JSONVariant, default=dict, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="job_matches")
    resume_version: Mapped["ResumeVersion"] = relationship(
        "ResumeVersion", back_populates="matches"
    )
    job: Mapped["Job"] = relationship("Job", back_populates="matches")
    explanation: Mapped["MatchExplanation | None"] = relationship(
        "MatchExplanation", back_populates="job_match", uselist=False, cascade="all, delete-orphan"
    )


class MatchExplanation(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "match_explanations"

    job_match_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("job_matches.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    matching_skills: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    missing_skills: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    relevant_experience: Mapped[list[str]] = mapped_column(
        JSONVariant, default=list, nullable=False
    )
    qualification_gaps: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    missing_keywords: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    score_reasons: Mapped[dict[str, Any]] = mapped_column(JSONVariant, default=dict, nullable=False)
    recommendations: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)

    job_match: Mapped["JobMatch"] = relationship("JobMatch", back_populates="explanation")
