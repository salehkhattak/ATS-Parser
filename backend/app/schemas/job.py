from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class JobSourceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    provider_key: str
    display_name: str
    source_type: str
    is_enabled: bool
    rate_limit_per_minute: int
    last_synced_at: datetime | None = None
    last_error: str | None = None


class JobCardResponse(BaseModel):
    id: str
    external_job_id: str
    title: str
    company_name: str
    company_logo_url: str | None = None
    source_key: str
    source_name: str
    location: str | None = None
    country: str | None = None
    workplace_type: str | None = None
    employment_type: str | None = None
    experience_level: str | None = None
    salary_min: int | None = None
    salary_max: int | None = None
    salary_currency: str | None = None
    required_skills: list[str] = Field(default_factory=list)
    original_job_url: str
    application_url: str
    posted_at: datetime | None = None
    collected_at: datetime
    last_verified_at: datetime
    is_saved: bool = False
    estimated_match_score: float | None = None
    matched_skills: list[str] = Field(default_factory=list)


class JobDetailResponse(JobCardResponse):
    description: str
    preferred_skills: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)
    qualifications: list[str] = Field(default_factory=list)
    experience_requirements: str | None = None


class JobListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[JobCardResponse]


ApplicationStatusType = Literal[
    "interested", "saved", "applied", "assessment", "interview", "rejected", "offer"
]


class ApplicationCreateRequest(BaseModel):
    job_id: str | None = None
    resume_version_id: str | None = None
    company_name: str = Field(..., min_length=1, max_length=255)
    job_title: str = Field(..., min_length=1, max_length=300)
    job_url: str | None = Field(default=None, max_length=1000)
    location: str | None = Field(default=None, max_length=255)
    status: ApplicationStatusType = "interested"
    applied_at: datetime | None = None
    next_interview_at: datetime | None = None
    initial_note: str | None = Field(default=None, max_length=4000)


class ApplicationUpdateRequest(BaseModel):
    status: ApplicationStatusType | None = None
    applied_at: datetime | None = None
    next_interview_at: datetime | None = None
    job_url: str | None = Field(default=None, max_length=1000)
    location: str | None = Field(default=None, max_length=255)


class ApplicationNoteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    content: str
    created_at: datetime


class ApplicationResponse(BaseModel):
    id: str
    job_id: str | None = None
    resume_version_id: str | None = None
    company_name: str
    job_title: str
    job_url: str | None = None
    location: str | None = None
    status: str
    applied_at: datetime | None = None
    next_interview_at: datetime | None = None
    status_history: list[dict] = Field(default_factory=list)
    notes: list[ApplicationNoteResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
