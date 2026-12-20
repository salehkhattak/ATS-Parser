from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import (
    Base,
    EmbeddingVector,
    JSONVariant,
    UUIDPrimaryKeyMixin,
    utc_now,
)

if TYPE_CHECKING:
    from app.models.match import JobMatch
    from app.models.user import User


class Company(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    website_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(120), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    jobs: Mapped[list["Job"]] = relationship("Job", back_populates="company")


class JobSource(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "job_sources"

    provider_key: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    display_name: Mapped[str] = mapped_column(String(120), nullable=False)
    source_type: Mapped[str] = mapped_column(String(40), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    rate_limit_per_minute: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str | None] = mapped_column(Text, nullable=True)

    jobs: Mapped[list["Job"]] = relationship("Job", back_populates="source")


class Job(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "jobs"
    __table_args__ = (
        UniqueConstraint("source_id", "external_job_id", name="uq_jobs_source_external_id"),
    )

    source_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("job_sources.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    company_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("companies.id", ondelete="RESTRICT"), index=True, nullable=False
    )
    external_job_id: Mapped[str] = mapped_column(String(255), nullable=False)
    dedup_hash: Mapped[str] = mapped_column(String(64), index=True, nullable=False)

    title: Mapped[str] = mapped_column(String(300), index=True, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_skills: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    preferred_skills: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    responsibilities: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)
    qualifications: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)

    experience_requirements: Mapped[str | None] = mapped_column(String(255), nullable=True)
    experience_level: Mapped[str | None] = mapped_column(String(40), index=True, nullable=True)
    min_experience_years: Mapped[float | None] = mapped_column(Numeric(4, 1), nullable=True)

    salary_min: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    salary_max: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_currency: Mapped[str | None] = mapped_column(String(10), nullable=True)

    employment_type: Mapped[str | None] = mapped_column(String(40), index=True, nullable=True)
    workplace_type: Mapped[str | None] = mapped_column(String(30), index=True, nullable=True)
    location: Mapped[str | None] = mapped_column(String(255), index=True, nullable=True)
    country: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)

    original_job_url: Mapped[str] = mapped_column(String(1000), nullable=False)
    application_url: Mapped[str] = mapped_column(String(1000), nullable=False)

    # Actual employer posting date vs system collection date
    posted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), index=True, nullable=True
    )
    collected_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    last_verified_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True, nullable=False)
    embedding: Mapped[list[float] | None] = mapped_column(EmbeddingVector(1536), nullable=True)

    source: Mapped["JobSource"] = relationship("JobSource", back_populates="jobs")
    company: Mapped["Company"] = relationship("Company", back_populates="jobs")
    skills: Mapped[list["JobSkill"]] = relationship(
        "JobSkill", back_populates="job", cascade="all, delete-orphan"
    )
    matches: Mapped[list["JobMatch"]] = relationship(
        "JobMatch", back_populates="job", cascade="all, delete-orphan"
    )


class JobSkill(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "job_skills"

    job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    skill_name: Mapped[str] = mapped_column(String(120), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    job: Mapped["Job"] = relationship("Job", back_populates="skills")


class SavedJob(Base, UUIDPrimaryKeyMixin):
    __tablename__ = "saved_jobs"
    __table_args__ = (UniqueConstraint("user_id", "job_id", name="uq_saved_jobs_user_job"),)

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False
    )
    job_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("jobs.id", ondelete="CASCADE"), index=True, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="saved_jobs")
    job: Mapped["Job"] = relationship("Job")
