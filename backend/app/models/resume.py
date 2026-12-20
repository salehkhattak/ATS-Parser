from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import (
    Base,
    EmbeddingVector,
    JSONVariant,
    TimestampMixin,
    UUIDPrimaryKeyMixin,
    utc_now,
)

if TYPE_CHECKING:
    from app.models.job import Job
    from app.models.match import JobMatch
    from app.models.user import User


class Resume(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "resumes"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    current_version_id: Mapped[str | None] = mapped_column(String(36), nullable=True)

    user: Mapped["User"] = relationship("User", back_populates="resumes")
    versions: Mapped[list["ResumeVersion"]] = relationship(
        "ResumeVersion",
        back_populates="resume",
        cascade="all, delete-orphan",
        order_by="desc(ResumeVersion.version_number)",
    )


class ResumeVersion(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "resume_versions"

    resume_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("resumes.id", ondelete="CASCADE"), index=True, nullable=False
    )
    version_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_format: Mapped[str] = mapped_column(String(16), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    file_sha256: Mapped[str] = mapped_column(String(64), index=True, nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)

    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    document_diagnostics: Mapped[dict[str, Any]] = mapped_column(
        JSONVariant, default=dict, nullable=False
    )
    structured_profile: Mapped[dict[str, Any]] = mapped_column(
        JSONVariant, default=dict, nullable=False
    )
    ats_score: Mapped[float | None] = mapped_column(Numeric(5, 2), index=True, nullable=True)
    ats_report: Mapped[dict[str, Any] | None] = mapped_column(JSONVariant, nullable=True)

    parse_status: Mapped[str] = mapped_column(String(30), default="completed", nullable=False)
    extraction_method: Mapped[str] = mapped_column(String(50), default="heuristic", nullable=False)
    embedding: Mapped[list[float] | None] = mapped_column(EmbeddingVector(1536), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    resume: Mapped["Resume"] = relationship("Resume", back_populates="versions")
    skills: Mapped[list["ResumeSkill"]] = relationship(
        "ResumeSkill", back_populates="resume_version", cascade="all, delete-orphan"
    )
    matches: Mapped[list["JobMatch"]] = relationship(
        "JobMatch", back_populates="resume_version", cascade="all, delete-orphan"
    )
    recommendations: Mapped[list["ResumeRecommendation"]] = relationship(
        "ResumeRecommendation", back_populates="resume_version", cascade="all, delete-orphan"
    )


class ResumeSkill(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "resume_skills"

    resume_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("resume_versions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    skill_name: Mapped[str] = mapped_column(String(120), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), default="technical", nullable=False)
    evidenced_in_experience: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    resume_version: Mapped["ResumeVersion"] = relationship("ResumeVersion", back_populates="skills")


class ResumeRecommendation(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "resume_recommendations"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    resume_version_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("resume_versions.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    job_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="SET NULL"), index=True, nullable=True
    )

    category: Mapped[str] = mapped_column(String(60), nullable=False)
    target_section: Mapped[str] = mapped_column(String(80), nullable=False)
    original_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    suggested_text: Mapped[str] = mapped_column(Text, nullable=False)
    rationale: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(25), default="pending", nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="recommendations")
    resume_version: Mapped["ResumeVersion"] = relationship(
        "ResumeVersion", back_populates="recommendations"
    )
    job: Mapped["Job | None"] = relationship("Job")
