# REST API Contracts (`/api/v1`)

All endpoints return `application/json` (except binary resume exports), enforce strict Pydantic v2 validation, use Bearer JWT authentication (`Authorization: Bearer <token>`) on protected routes, and follow consistent error envelopes:

```json
{
  "detail": "Human-readable message",
  "error_code": "VALIDATION_ERROR",
  "request_id": "req_91a8f2c4"
}
```

---

## 1. Authentication & Profile

### `POST /api/v1/auth/register`
Creates a user account and initializes an associated `UserProfile`.
- **Request**:
```json
{
  "email": "alex.chen@example.com",
  "password": "StrongPassword!2026",
  "full_name": "Alex Chen"
}
```
- **Response (`201 Created`)**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "b62f5a1e-8c80-4e2c-a6d0-79a4b7d6f201",
    "email": "alex.chen@example.com",
    "full_name": "Alex Chen",
    "is_active": true,
    "created_at": "2026-12-20T16:00:00Z"
  }
}
```

### `POST /api/v1/auth/login`
Authenticates credentials and issues a signed JWT.
- **Request**: `{ "email": "alex.chen@example.com", "password": "StrongPassword!2026" }`
- **Response (`200 OK`)**: Same `TokenResponse` envelope as `/register`.

### `GET /api/v1/auth/me`
Returns authenticated user identity and profile summary.

### `GET /api/v1/profile` & `PATCH /api/v1/profile`
Reads or updates career preferences (`headline`, `location`, `phone`, `linkedin_url`, `github_url`, `portfolio_url`, `target_roles`, `target_locations`, `preferred_workplace`, `years_of_experience`, `salary_expectation_min`, `salary_currency`).

---

## 2. Resumes & ATS Readiness Analysis

### `POST /api/v1/resumes/upload`
Multipart form upload (`multipart/form-data`) accepting `.pdf` or `.docx` up to 10 MB.
- **Form Fields**:
  - `file`: Binary PDF or DOCX file (required)
  - `title`: Optional resume title (defaults to filename stem)
  - `is_primary`: Optional boolean (`true` / `false`)
  - `resume_id`: Optional UUID (when uploading a new version of an existing resume)
- **Pipeline Executed**:
  1. Magic-byte, size, macro, zip-bomb, and malicious PDF action validation.
  2. Object storage write (`resumes/{user_id}/{version_uuid}.{ext}`).
  3. Structural text & layout diagnostic extraction (`PyMuPDF` / `python-docx`).
  4. Structured JSON candidate extraction (11 domains) + skill normalization.
  5. 9-category General ATS Readiness analysis & scoring.
- **Response (`201 Created`)**: `ResumeDetailResponse` containing structured profile and full ATS report.

### `GET /api/v1/resumes`
Lists all resumes belonging to the authenticated user (`id`, `title`, `is_primary`, `latest_version`, `ats_score`, `file_format`, `updated_at`).

### `GET /api/v1/resumes/{id}`
Returns full resume metadata, version list, extracted skills, and active `structured_profile`:
```json
{
  "id": "uuid",
  "title": "Senior Backend & Cloud Engineer Resume",
  "is_primary": true,
  "current_version": {
    "id": "uuid",
    "version_number": 1,
    "original_filename": "alex_chen_resume.pdf",
    "file_format": "pdf",
    "file_size_bytes": 148220,
    "ats_score": 84.5,
    "parse_status": "completed",
    "extraction_method": "openai",
    "structured_profile": {
      "full_name": "Alex Chen",
      "contact_info": {
        "email": "alex.chen@example.com",
        "phone": "+1-415-555-0192",
        "location": "San Francisco, CA",
        "linkedin_url": "https://linkedin.com/in/alexchen",
        "github_url": "https://github.com/alexchen",
        "portfolio_url": null
      },
      "professional_summary": "...",
      "skills": ["System Design", "Agile Delivery", "Technical Leadership"],
      "technical_skills": ["Python", "FastAPI", "PostgreSQL", "Kubernetes", "Terraform", "AWS"],
      "tools_and_technologies": ["Docker", "GitHub Actions", "Redis", "Datadog"],
      "work_experience": [],
      "education": [],
      "certifications": [],
      "projects": [],
      "achievements": []
    }
  }
}
```

### `POST /api/v1/resumes/{id}/analyze`
Re-triggers structured extraction and ATS-readiness analysis on the active (or specified) version.

### `GET /api/v1/resumes/{id}/report`
Returns the dedicated **General ATS-Readiness Report** (strictly separated from job-specific matching):
```json
{
  "resume_id": "uuid",
  "resume_version_id": "uuid",
  "overall_score": 84.5,
  "readiness_level": "strong",
  "category_scores": [
    {
      "key": "contact_completeness",
      "label": "Contact Information Completeness",
      "score": 95.0,
      "weight": 0.10,
      "status": "strong",
      "findings": ["Email, phone, location, LinkedIn, and GitHub detected in body text."],
      "recommendations": []
    }
  ],
  "missing_information": ["Portfolio URL (optional)", "Certifications section"],
  "weak_sections": [
    {
      "section": "Work Experience",
      "issue": "2 of 7 bullets lack measurable impact metrics.",
      "severity": "medium"
    }
  ],
  "recommendations": [
    {
      "priority": "high",
      "category": "achievement_quality",
      "title": "Quantify deployment pipeline outcomes",
      "action": "Add concrete latency, release frequency, or failure-rate improvements to unquantified bullets."
    }
  ],
  "document_diagnostics": {
    "page_count": 1,
    "word_count": 512,
    "bullet_count": 14,
    "quantified_bullet_count": 9,
    "detected_sections": ["Summary", "Experience", "Skills", "Projects", "Education"],
    "has_tables": false,
    "has_multi_column_hazard": false,
    "header_trapped_contact": false
  }
}
```

### `PATCH /api/v1/resumes/{id}`
Updates `title` or sets `is_primary: true`.

### `DELETE /api/v1/resumes/{id}`
Permanently deletes the resume, all versions/analyses, and purges stored binaries from object storage (`204 No Content`).

---

## 3. Job Aggregation & Discovery (Phase 3+)

- `GET /api/v1/jobs` — Paginated search & filter (`q`, `title`, `company`, `country`, `location`, `workplace_type`, `experience_level`, `employment_type`, `salary_min`, `salary_max`, `skills`, `source`, `posted_within_days`, `resume_id`). Clearly returns both `posted_at` and `collected_at`.
- `GET /api/v1/jobs/{id}` — Full normalized job listing, source attribution, direct `original_job_url` and `application_url`.
- `GET /api/v1/jobs/sources` — Configured authorized provider statuses (`greenhouse`, `lever`, `ashby`, `adzuna`, `remotive`, `wellfound`).
- `POST /api/v1/jobs/{id}/save` & `DELETE /api/v1/jobs/{id}/save` — Bookmark / unbookmark job.

---

## 4. Hybrid AI Job Matching (Phase 4+)

- `POST /api/v1/matches/analyze` — Accepts `{ "resume_id": "uuid", "job_id": "uuid", "weights": { ...optional custom weights... } }`. Computes 0–100 *Estimated Compatibility Score* across Required Skills (30%), Experience Relevance (20%), Technical Skills (15%), Education & Qualifications (10%), JD Keywords (10%), Responsibilities Alignment (10%), and Preferred Qualifications (5%).
- `GET /api/v1/matches` — Lists user's historical match evaluations.
- `GET /api/v1/matches/{id}` — Full score breakdown + `MatchExplanation`.

---

## 5. Grounded AI Resume Improver (Phase 5+)

- `POST /api/v1/resumes/{id}/improve` — Accepts `{ "job_id": "optional-uuid", "focus_areas": ["bullets", "summary", "keywords"] }`. Generates grounded before/after suggestions without fabricating claims.
- `GET /api/v1/recommendations` — Lists recommendations filterable by `resume_id`, `job_id`, and `status`.
- `PATCH /api/v1/recommendations/{id}` — Accept or reject an individual suggestion (`{ "status": "accepted" | "rejected" }`).
- `GET /api/v1/resumes/{id}/export?format=pdf|docx` — Exports resume incorporating accepted recommendations.

---

## 6. Career Application Tracker (Phase 6+)

- `GET /api/v1/applications` — Lists tracked applications with status filters and funnel analytics (`interested`, `saved`, `applied`, `assessment`, `interview`, `rejected`, `offer`).
- `POST /api/v1/applications` — Adds a platform job or custom opportunity to the tracker.
- `PATCH /api/v1/applications/{id}` — Updates status, `applied_at`, `next_interview_at`.
- `DELETE /api/v1/applications/{id}` — Removes tracked entry.
- `POST /api/v1/applications/{id}/notes` — Appends a timestamped note to an application.
