# Database Schema Design — PostgreSQL 16 + `pgvector`

## 1. Entity-Relationship Overview

All primary entities use UUID primary keys (`uuid`), timezone-aware `created_at` and `updated_at` timestamps (`TIMESTAMPTZ`), explicit foreign key cascades, composite lookup indexes, and user ownership constraints. Vector columns leverage PostgreSQL `pgvector` (`vector(1536)`) with HNSW cosine-distance indexes (`vector_cosine_ops`).

```mermaid
erDiagram
    USERS ||--o| USER_PROFILES : "has profile"
    USERS ||--o{ RESUMES : "owns"
    RESUMES ||--o{ RESUME_VERSIONS : "versions"
    RESUME_VERSIONS ||--o{ RESUME_SKILLS : "extracts"
    COMPANIES ||--o{ JOBS : "employs"
    JOB_SOURCES ||--o{ JOBS : "ingests"
    JOBS ||--o{ JOB_SKILLS : "requires"
    USERS ||--o{ SAVED_JOBS : "bookmarks"
    JOBS ||--o{ SAVED_JOBS : "bookmarked in"
    USERS ||--o{ JOB_MATCHES : "evaluates"
    RESUME_VERSIONS ||--o{ JOB_MATCHES : "compared in"
    JOBS ||--o{ JOB_MATCHES : "matched against"
    JOB_MATCHES ||--|| MATCH_EXPLANATIONS : "explains"
    USERS ||--o{ RESUME_RECOMMENDATIONS : "receives"
    RESUME_VERSIONS ||--o{ RESUME_RECOMMENDATIONS : "improves"
    JOBS |o--o{ RESUME_RECOMMENDATIONS : "tailored for"
    USERS ||--o{ APPLICATIONS : "tracks"
    JOBS |o--o{ APPLICATIONS : "applied to"
    RESUME_VERSIONS |o--o{ APPLICATIONS : "submitted with"
    APPLICATIONS ||--o{ APPLICATION_NOTES : "logs"
```

---

## 2. Detailed Relational Table Specifications (15 Core Tables)

### 2.1 `users`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Unique user identifier |
| `email` | `VARCHAR(255)` | `UNIQUE, NOT NULL, INDEX` | Normalized lowercase email |
| `hashed_password` | `VARCHAR(255)` | `NOT NULL` | Bcrypt password hash |
| `full_name` | `VARCHAR(200)` | `NOT NULL` | Display name |
| `is_active` | `BOOLEAN` | `NOT NULL, DEFAULT true` | Account status |
| `is_verified` | `BOOLEAN` | `NOT NULL, DEFAULT false` | Email verification flag |
| `last_login_at` | `TIMESTAMPTZ` | `NULL` | Last successful login timestamp |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Record creation time |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Last update time |

### 2.2 `user_profiles`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Profile ID |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE, UNIQUE` | 1:1 owner constraint |
| `headline` | `VARCHAR(255)` | `NULL` | Professional title/headline |
| `location` | `VARCHAR(150)` | `NULL` | City / Country |
| `phone` | `VARCHAR(50)` | `NULL` | Contact phone |
| `linkedin_url` | `VARCHAR(500)` | `NULL` | LinkedIn profile URL |
| `github_url` | `VARCHAR(500)` | `NULL` | GitHub URL |
| `portfolio_url` | `VARCHAR(500)` | `NULL` | Personal site URL |
| `target_roles` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Desired job titles |
| `target_locations` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Preferred regions/countries |
| `preferred_workplace` | `VARCHAR(30)` | `NULL` | `remote`, `hybrid`, `onsite`, `any` |
| `years_of_experience` | `NUMERIC(4,1)` | `NULL` | Total career experience |
| `salary_expectation_min` | `INTEGER` | `NULL` | Target minimum base compensation |
| `salary_currency` | `VARCHAR(10)` | `DEFAULT 'USD'` | ISO currency code |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |

### 2.3 `resumes`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Logical resume container ID |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE, INDEX` | Strict user ownership |
| `title` | `VARCHAR(255)` | `NOT NULL` | User-friendly resume label |
| `is_primary` | `BOOLEAN` | `NOT NULL, DEFAULT false` | Default resume for job discovery matching |
| `current_version_id` | `UUID` | `NULL` | Pointer to active `resume_versions.id` |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |

### 2.4 `resume_versions`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Version identifier |
| `resume_id` | `UUID` | `FK(resumes.id) ON DELETE CASCADE, INDEX` | Parent resume |
| `version_number` | `INTEGER` | `NOT NULL` | Monotonic version (`1, 2, ...`) |
| `original_filename` | `VARCHAR(255)` | `NOT NULL` | Sanitized original upload name |
| `file_format` | `VARCHAR(16)` | `NOT NULL` | `pdf` or `docx` |
| `file_size_bytes` | `INTEGER` | `NOT NULL` | Binary size |
| `file_sha256` | `VARCHAR(64)` | `NOT NULL, INDEX` | Content integrity hash |
| `storage_key` | `VARCHAR(512)` | `NOT NULL` | Object storage key (`resumes/{user}/{uuid}`) |
| `raw_text` | `TEXT` | `NOT NULL` | Extracted plain text |
| `document_diagnostics` | `JSONB` | `NOT NULL` | Page count, layout flags, header/table warnings |
| `structured_profile` | `JSONB` | `NOT NULL` | Validated candidate JSON (11 extraction domains) |
| `ats_score` | `NUMERIC(5,2)` | `NULL, INDEX` | Overall general ATS readiness score (0–100) |
| `ats_report` | `JSONB` | `NULL` | Full 9-category scores, missing items, weak sections, fixes |
| `parse_status` | `VARCHAR(30)` | `NOT NULL` | `pending`, `processing`, `completed`, `failed` |
| `extraction_method` | `VARCHAR(50)` | `NOT NULL` | `openai`, `gemini`, `groq`, or `heuristic` |
| `embedding` | `VECTOR(1536)` | `NULL` | Semantic profile embedding (`pgvector`) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |

### 2.5 `resume_skills`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Skill row ID |
| `resume_version_id` | `UUID` | `FK(resume_versions.id) ON DELETE CASCADE, INDEX` | Source version |
| `skill_name` | `VARCHAR(120)` | `NOT NULL` | Display skill name |
| `normalized_name` | `VARCHAR(120)` | `NOT NULL, INDEX` | Canonical lowercase token (`kubernetes`, `python`) |
| `category` | `VARCHAR(50)` | `NOT NULL` | `technical`, `tool`, `general`, `soft` |
| `evidenced_in_experience` | `BOOLEAN` | `NOT NULL, DEFAULT false` | True if corroborated inside work/project bullets |

### 2.6 `companies`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Company ID |
| `name` | `VARCHAR(255)` | `NOT NULL, INDEX` | Canonical company name |
| `slug` | `VARCHAR(255)` | `UNIQUE, NOT NULL` | URL-safe normalized identifier |
| `website_url` | `VARCHAR(500)` | `NULL` | Official company domain |
| `logo_url` | `VARCHAR(500)` | `NULL` | Company logo asset URL |
| `industry` | `VARCHAR(120)` | `NULL` | Sector classification |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |

### 2.7 `job_sources`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Source registry ID |
| `provider_key` | `VARCHAR(60)` | `UNIQUE, NOT NULL` | `greenhouse`, `lever`, `ashby`, `adzuna`, `remotive`, `wellfound` |
| `display_name` | `VARCHAR(120)` | `NOT NULL` | Human-readable source label |
| `source_type` | `VARCHAR(40)` | `NOT NULL` | `ats_public_api`, `aggregator_api`, `authorized_feed` |
| `is_enabled` | `BOOLEAN` | `NOT NULL, DEFAULT true` | Operational toggle |
| `rate_limit_per_minute` | `INTEGER` | `NOT NULL, DEFAULT 60` | Adapter rate budget |
| `last_synced_at` | `TIMESTAMPTZ` | `NULL` | Last successful ingestion run |
| `last_error` | `TEXT` | `NULL` | Diagnostic message on failure |

### 2.8 `jobs`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Internal job UUID |
| `source_id` | `UUID` | `FK(job_sources.id) ON DELETE RESTRICT, INDEX` | Provider attribution |
| `company_id` | `UUID` | `FK(companies.id) ON DELETE RESTRICT, INDEX` | Hiring company |
| `external_job_id` | `VARCHAR(255)` | `NOT NULL` | Provider-native job ID (`UNIQUE(source_id, external_job_id)`) |
| `dedup_hash` | `VARCHAR(64)` | `NOT NULL, INDEX` | Normalized `(company + title + location)` fingerprint |
| `title` | `VARCHAR(300)` | `NOT NULL, INDEX` | Job title |
| `description` | `TEXT` | `NOT NULL` | Clean normalized description |
| `required_skills` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Extracted required skills |
| `preferred_skills` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Extracted nice-to-have skills |
| `responsibilities` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Core job duties |
| `qualifications` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Degree/certification/clearance requirements |
| `experience_requirements` | `VARCHAR(255)` | `NULL` | Text summary (e.g., `3-5 years`) |
| `experience_level` | `VARCHAR(40)` | `NULL, INDEX` | `entry`, `mid`, `senior`, `staff`, `lead` |
| `min_experience_years` | `NUMERIC(4,1)` | `NULL` | Parsed minimum years |
| `salary_min` | `INTEGER` | `NULL, INDEX` | Minimum annual salary |
| `salary_max` | `INTEGER` | `NULL` | Maximum annual salary |
| `salary_currency` | `VARCHAR(10)` | `NULL` | Currency code |
| `employment_type` | `VARCHAR(40)` | `NULL, INDEX` | `full_time`, `part_time`, `contract`, `internship` |
| `workplace_type` | `VARCHAR(30)` | `NULL, INDEX` | `remote`, `hybrid`, `onsite` |
| `location` | `VARCHAR(255)` | `NULL, INDEX` | Formatted location string |
| `country` | `VARCHAR(100)` | `NULL, INDEX` | Standardized country |
| `original_job_url` | `VARCHAR(1000)` | `NOT NULL` | Canonical job listing URL |
| `application_url` | `VARCHAR(1000)` | `NOT NULL` | Direct external application URL |
| `posted_at` | `TIMESTAMPTZ` | `NULL, INDEX` | **Actual employer posting date** (null if undisclosed by feed) |
| `collected_at` | `TIMESTAMPTZ` | `NOT NULL` | **Date our system first ingested the job** |
| `last_verified_at` | `TIMESTAMPTZ` | `NOT NULL` | Last feed verification timestamp |
| `expires_at` | `TIMESTAMPTZ` | `NULL` | Expiration cutoff |
| `is_active` | `BOOLEAN` | `NOT NULL, DEFAULT true, INDEX` | Active availability status |
| `embedding` | `VECTOR(1536)` | `NULL` | Semantic job embedding (`pgvector`) |

### 2.9 `job_skills`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Row ID |
| `job_id` | `UUID` | `FK(jobs.id) ON DELETE CASCADE, INDEX` | Parent job |
| `skill_name` | `VARCHAR(120)` | `NOT NULL` | Display skill |
| `normalized_name` | `VARCHAR(120)` | `NOT NULL, INDEX` | Canonical lowercase skill |
| `is_required` | `BOOLEAN` | `NOT NULL, DEFAULT true` | Required vs preferred flag |

### 2.10 `job_matches`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Match evaluation ID |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE, INDEX` | Owner |
| `resume_version_id` | `UUID` | `FK(resume_versions.id) ON DELETE CASCADE, INDEX` | Evaluated resume version |
| `job_id` | `UUID` | `FK(jobs.id) ON DELETE CASCADE, INDEX` | Target job |
| `overall_score` | `NUMERIC(5,2)` | `NOT NULL, INDEX` | Estimated compatibility score (0–100) |
| `dimension_scores` | `JSONB` | `NOT NULL` | Individual 0–100 scores across the 7 weighted dimensions |
| `weights_used` | `JSONB` | `NOT NULL` | Snapshot of weights (`30/20/15/10/10/10/5`) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Evaluation timestamp |

### 2.11 `match_explanations`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Explanation ID |
| `job_match_id` | `UUID` | `FK(job_matches.id) ON DELETE CASCADE, UNIQUE` | 1:1 with `job_matches` |
| `matching_skills` | `JSONB` | `NOT NULL` | Verified intersecting skills |
| `missing_skills` | `JSONB` | `NOT NULL` | Required/preferred skills absent from resume |
| `relevant_experience` | `JSONB` | `NOT NULL` | Grounded experience alignment evidence |
| `qualification_gaps` | `JSONB` | `NOT NULL` | Degree, clearance, or years-of-experience gaps |
| `missing_keywords` | `JSONB` | `NOT NULL` | High-signal domain keywords absent from resume |
| `score_reasons` | `JSONB` | `NOT NULL` | Human-readable rationale per scoring dimension |
| `recommendations` | `JSONB` | `NOT NULL` | Grounded resume tailoring steps |

### 2.12 `resume_recommendations`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Recommendation item ID |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE, INDEX` | Owner |
| `resume_version_id` | `UUID` | `FK(resume_versions.id) ON DELETE CASCADE, INDEX` | Target resume version |
| `job_id` | `UUID` | `FK(jobs.id) ON DELETE SET NULL, NULL, INDEX` | Optional target job context |
| `category` | `VARCHAR(60)` | `NOT NULL` | `bullet_rewrite`, `summary`, `keywords`, `achievement`, `skills_layout`, `missing_section` |
| `target_section` | `VARCHAR(80)` | `NOT NULL` | Section identifier |
| `original_text` | `TEXT` | `NULL` | Before snippet from actual resume |
| `suggested_text` | `TEXT` | `NOT NULL` | Grounded rewrite (uses `[metric placeholder]` instead of fabricating numbers) |
| `rationale` | `TEXT` | `NOT NULL` | Why this improves ATS/recruiter clarity |
| `status` | `VARCHAR(25)` | `NOT NULL, DEFAULT 'pending'` | `pending`, `accepted`, `rejected` |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |

### 2.13 `saved_jobs`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Bookmark ID |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE` | Owner (`UNIQUE(user_id, job_id)`) |
| `job_id` | `UUID` | `FK(jobs.id) ON DELETE CASCADE` | Saved job |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Saved timestamp |

### 2.14 `applications`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Application tracker ID |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE, INDEX` | Owner |
| `job_id` | `UUID` | `FK(jobs.id) ON DELETE SET NULL, NULL` | Linked platform job (nullable for external entries) |
| `resume_version_id` | `UUID` | `FK(resume_versions.id) ON DELETE SET NULL, NULL` | Resume version used |
| `company_name` | `VARCHAR(255)` | `NOT NULL` | Snapshot company name |
| `job_title` | `VARCHAR(300)` | `NOT NULL` | Snapshot job title |
| `job_url` | `VARCHAR(1000)` | `NULL` | Application link |
| `location` | `VARCHAR(255)` | `NULL` | Job location |
| `status` | `VARCHAR(30)` | `NOT NULL, INDEX` | `interested`, `saved`, `applied`, `assessment`, `interview`, `rejected`, `offer` |
| `applied_at` | `TIMESTAMPTZ` | `NULL` | Submission date |
| `next_interview_at` | `TIMESTAMPTZ` | `NULL` | Upcoming interview timestamp |
| `status_history` | `JSONB` | `NOT NULL, DEFAULT '[]'` | Chronological audit log of status transitions |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |

### 2.15 `application_notes`
| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `UUID` | `PK` | Note ID |
| `application_id` | `UUID` | `FK(applications.id) ON DELETE CASCADE, INDEX` | Parent application |
| `user_id` | `UUID` | `FK(users.id) ON DELETE CASCADE` | Author constraint |
| `content` | `TEXT` | `NOT NULL` | User note / interview prep detail |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |
| `updated_at` | `TIMESTAMPTZ` | `NOT NULL` | Timestamp |
