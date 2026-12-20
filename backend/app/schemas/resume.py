from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ContactInfoSchema(BaseModel):
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None


class WorkExperienceItem(BaseModel):
    company: str | None = None
    title: str | None = None
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = False
    bullets: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)


class EducationItem(BaseModel):
    institution: str | None = None
    degree: str | None = None
    field_of_study: str | None = None
    graduation_date: str | None = None
    gpa: str | None = None
    details: list[str] = Field(default_factory=list)


class CertificationItem(BaseModel):
    name: str
    issuer: str | None = None
    issue_date: str | None = None
    credential_id: str | None = None


class ProjectItem(BaseModel):
    name: str
    role: str | None = None
    description: str | None = None
    bullets: list[str] = Field(default_factory=list)
    technologies: list[str] = Field(default_factory=list)
    url: str | None = None


class StructuredResumeProfile(BaseModel):
    full_name: str | None = None
    contact_info: ContactInfoSchema = Field(default_factory=ContactInfoSchema)
    professional_summary: str | None = None
    skills: list[str] = Field(default_factory=list)
    technical_skills: list[str] = Field(default_factory=list)
    work_experience: list[WorkExperienceItem] = Field(default_factory=list)
    education: list[EducationItem] = Field(default_factory=list)
    certifications: list[CertificationItem] = Field(default_factory=list)
    projects: list[ProjectItem] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    tools_and_technologies: list[str] = Field(default_factory=list)
    estimated_total_experience_years: float | None = None


class DocumentDiagnostics(BaseModel):
    file_format: Literal["pdf", "docx"]
    page_count: int = 1
    word_count: int = 0
    character_count: int = 0
    bullet_count: int = 0
    quantified_bullet_count: int = 0
    action_verb_bullet_count: int = 0
    detected_sections: list[str] = Field(default_factory=list)
    has_tables: bool = False
    has_multi_column_hazard: bool = False
    header_trapped_contact: bool = False
    image_only_warning: bool = False
    hyperlinks_count: int = 0


class ATSCategoryScore(BaseModel):
    key: str
    label: str
    score: float = Field(..., ge=0, le=100)
    weight: float = Field(..., ge=0, le=1)
    status: Literal["strong", "moderate", "needs_attention"]
    findings: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)


class WeakSectionItem(BaseModel):
    section: str
    issue: str
    severity: Literal["high", "medium", "low"]
    suggestion: str


class ATSRecommendationItem(BaseModel):
    priority: Literal["high", "medium", "low"]
    category: str
    title: str
    action: str


class ATSReadinessReport(BaseModel):
    overall_score: float = Field(..., ge=0, le=100)
    readiness_level: Literal["strong", "moderate", "needs_attention"]
    disclaimer: str = (
        "General ATS Readiness Score evaluates parseability, structural completeness, "
        "and writing impact independently of any specific job description. It does not "
        "represent proprietary internal algorithms of Greenhouse, Lever, Ashby, or Workday."
    )
    category_scores: list[ATSCategoryScore]
    missing_information: list[str] = Field(default_factory=list)
    weak_sections: list[WeakSectionItem] = Field(default_factory=list)
    recommendations: list[ATSRecommendationItem] = Field(default_factory=list)
    document_diagnostics: DocumentDiagnostics


class ResumeSkillResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    skill_name: str
    normalized_name: str
    category: str
    evidenced_in_experience: bool


class ResumeVersionSummary(BaseModel):
    id: str
    version_number: int
    original_filename: str
    file_format: str
    file_size_bytes: int
    ats_score: float | None = None
    parse_status: str
    extraction_method: str
    created_at: datetime


class ResumeVersionDetail(ResumeVersionSummary):
    document_diagnostics: DocumentDiagnostics
    structured_profile: StructuredResumeProfile
    ats_report: ATSReadinessReport | None = None
    skills: list[ResumeSkillResponse] = Field(default_factory=list)


class ResumeListItemResponse(BaseModel):
    id: str
    title: str
    is_primary: bool
    created_at: datetime
    updated_at: datetime
    latest_version: ResumeVersionSummary | None = None


class ResumeDetailResponse(BaseModel):
    id: str
    title: str
    is_primary: bool
    created_at: datetime
    updated_at: datetime
    current_version: ResumeVersionDetail | None = None
    versions: list[ResumeVersionSummary] = Field(default_factory=list)


class ResumeUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    is_primary: bool | None = None


class ResumeReportResponse(BaseModel):
    resume_id: str
    resume_title: str
    resume_version_id: str
    version_number: int
    original_filename: str
    extraction_method: str
    analyzed_at: datetime
    report: ATSReadinessReport
