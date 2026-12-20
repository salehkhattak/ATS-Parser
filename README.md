# TalentLens — AI-Powered ATS Resume Analyzer & Job Intelligence Platform

A production-oriented, full-stack SaaS platform that combines an **AI-powered ATS Resume Analyzer**, **Authorized Multi-Source Job Aggregation Engine**, **Transparent Hybrid Job Matching System**, **Grounded Resume Improver**, and **Career Application Tracker**.

TalentLens helps job seekers understand how their resume actually parses and reads, discover authentic job openings from official APIs, measure transparent job-specific compatibility, identify concrete skill gaps, and manage their application pipeline from one dark-navy executive workspace.

---

## Core Design Principles

1. **General ATS Readiness ≠ Job-Specific Match**
   Resume parseability, section structure, and writing quality are scored across 9 general categories *independently* of any specific job description.
2. **Transparent Estimated Compatibility Scoring**
   Every compatibility score is explicitly presented as an **Estimated Compatibility Score** backed by open, configurable weights—never misrepresented as the proprietary internal ranking algorithm of Greenhouse, Lever, Ashby, or Workday.
3. **Zero Fabricated Jobs**
   Only real job listings from authorized public APIs and licensed feeds are ingested. Original employer posting dates (`posted_at`) are always stored separately from system collection timestamps (`collected_at`).
4. **Zero Hallucinated Candidate Claims**
   AI extraction and resume improvement prompts enforce strict grounding against the uploaded resume text. The platform never invents employers, degrees, certifications, metrics, or unconfirmed skills.
5. **Privacy & Tenant Isolation by Default**
   API keys stay strictly on the backend, logs redact sensitive credentials/tokens, every record is scoped to its owning user, and deleting a resume permanently purges both database rows and stored binaries.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend (Next.js 15 + React 19 + TypeScript)"]
        UI["7-Module Dark-Navy SaaS Workspace\nTailwind CSS • shadcn/ui • Recharts"]
    end

    subgraph Backend["Backend API & Async Tier (Python 3.12 + FastAPI)"]
        API["FastAPI REST API (/api/v1)\nJWT Auth • Rate Limiting • Validation"]
        Pipeline["Resume Intelligence Pipeline\nSecurity Check → PyMuPDF/DOCX → AI/NLP → 9-Cat ATS"]
        Worker["Celery Worker & Beat\nScheduled Job Sync • Expiration • Indexing"]
    end

    subgraph Data["Persistence & Infrastructure"]
        PG[("PostgreSQL 16 + pgvector\n15 Relational Tables + HNSW Indexes")]
        Redis[("Redis 7\nCelery Broker • Result Backend")]
        S3[("MinIO / S3 Object Storage\nPrivate Resume Binaries")]
    end

    subgraph External["External Services (Authorized Only)"]
        AI["Google Gemini / OpenAI / Groq API\nStructured JSON + Embeddings"]
        Jobs["Authorized Job APIs (Phase 3+)\nGreenhouse • Lever • Ashby • Adzuna • Remotive"]
    end

    UI <-->|"HTTPS / JSON + Bearer JWT"| API
    API --> Pipeline
    API --> PG
    API --> S3
    Pipeline --> AI
    Worker --> Redis
    Worker --> PG
    Worker --> Jobs
```

---

## Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend** | Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, `shadcn/ui` primitives, Recharts, Lucide Icons |
| **Backend** | Python 3.12, FastAPI, Pydantic v2, Pydantic Settings, SQLAlchemy 2.0, Alembic |
| **Database & Search** | PostgreSQL 16 + `pgvector` (HNSW cosine indexes), with automatic SQLite fallback for standalone local dev/tests |
| **AI & Embeddings** | Google Gemini API (`gemini-3.5-flash` & `gemini-embedding-001`), OpenAI API, Groq API, plus deterministic grounded NLP fallback |
| **Document Parsing** | `PyMuPDF` (`pymupdf`), `python-docx` |
| **Security** | `bcrypt` password hashing, JWT (`PyJWT`), sliding-window rate limiting, magic-byte/macro/XXE/JS upload guards, PII-redacted logging |
| **Async & Infra** | Docker, Docker Compose, Redis 7, Celery + Celery Beat, MinIO (S3-compatible via `boto3`), GitHub Actions CI |
| **Quality** | `pytest`, `ruff`, `tsc --noEmit`, Next.js production build checks |

---

## Project Implementation Roadmap

| Phase | Module | Status | Highlights |
| :--- | :--- | :--- | :--- |
| **Phase 1** | **Project Foundation** | ✅ Completed | Monorepo architecture, Docker Compose stack, GitHub Actions CI, 15-table schema + Alembic migration, JWT auth, profile API, rate limiting, S3/local storage, Next.js dark-navy shell |
| **Phase 2** | **Resume Intelligence** | ✅ Completed | Secure PDF/DOCX validator, `PyMuPDF` + `python-docx` structural parser, 11-domain structured JSON extraction, skill corroboration, 9-category ATS Readiness Engine, Recharts report UI, version history, delete-with-purge |
| **Phase 3** | **Job Aggregation Engine** | 🔜 Next | Independent provider adapters for Greenhouse, Lever, Ashby, Adzuna, Remotive, Wellfound; scheduled Celery sync, deduplication, expiration |
| **Phase 4** | **AI Job Matching Engine** | 📋 Planned | Hybrid exact-skill + `pgvector` semantic similarity matching with transparent configurable weights (`30/20/15/10/10/10/5`) |
| **Phase 5** | **AI Resume Improver** | 📋 Planned | Grounded before/after bullet rewrites, summary optimization, accept/reject diffs, clean PDF/DOCX export |
| **Phase 6** | **Application Tracker Analytics** | 📋 Planned | Full notes drawer, interview calendar tracking, conversion funnel charts (CRUD + 7-stage board already available) |
| **Phase 7** | **Production Hardening** | 📋 Planned | Mocked adapter test suite, E2E workflows, observability, deployment hardening |

---

## Key Features Implemented (Phases 1 & 2)

### 1. Authentication, Profiles & Security
- Account registration (`POST /api/v1/auth/register`) with email normalization and password strength validation.
- Login (`POST /api/v1/auth/login`) issuing signed JWT bearer tokens, backed by `bcrypt` (12 rounds).
- Authenticated user profile management (`GET /api/v1/auth/me`, `GET/PATCH /api/v1/profile`) for headline, links, target roles/locations, workplace preference, experience, and salary expectation.
- Row-level tenant isolation on every owned resource (cross-tenant access returns `404`).
- Sliding-window rate limiting protecting authentication and general API routes.
- Security response headers (`X-Request-ID`, `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`) and log redaction for Bearer tokens and API keys (`sk-`, `gsk_`, `AIza`, `AQ.`).

### 2. Secure Resume Upload & Parsing Pipeline
When a user uploads a `.pdf` or `.docx` file to `POST /api/v1/resumes/upload`:
1. **Security Validation** (`backend/app/services/resume/validator.py`):
   - Enforces extension allowlist (`.pdf`, `.docx`), MIME checks, and a 10 MB size ceiling.
   - Verifies file magic bytes (`%PDF-` for PDF, OOXML ZIP structure with `[Content_Types].xml` & `word/document.xml` for DOCX).
   - Rejects password-protected PDFs and PDFs containing active `/JavaScript`, `/Launch`, or `/RichMedia` actions.
   - Blocks macro-enabled Office payloads (`vbaProject.bin`), zip-bombs (> 50 MB uncompressed), and XML `<!DOCTYPE>` / `<!ENTITY>` declarations (XXE protection).
2. **Structural Parsing** (`backend/app/services/resume/parser.py`):
   - Extracts clean text, reading order, hyperlinks, bullet counts, strong action-verb counts, quantified metric counts, and standard section headings.
   - Detects ATS hazards: multi-column layouts, embedded tables, image-only/scanned PDFs, and contact information trapped in header/footer margins.
3. **Structured Candidate Extraction** (`backend/app/services/resume/extractor.py`):
   - Uses the unified AI Gateway (`Google Gemini`, `OpenAI`, or `Groq`) with automatic grounded heuristic fallback across **11 candidate domains**:
     - Full name, Contact info (email, phone, location, LinkedIn, GitHub, portfolio), Professional summary
     - Technical skills, Tools & technologies, General/domain skills
     - Work experience (including internships), Education, Certifications, Projects, Achievements
   - Flags each extracted skill with `evidenced_in_experience` when corroborated inside work or project descriptions.
4. **Semantic Vector Indexing** (`backend/app/services/ai/provider.py`):
   - Generates 1536-dimensional embeddings (`gemini-embedding-001` / OpenAI embeddings, with offline feature-hashed L2-normalized fallback) stored in `resume_versions.embedding` (`pgvector`) for Phase 4 job matching.
5. **Versioning & Storage Purge**:
   - Uploading against an existing `resume_id` increments `version_number` and keeps full version history.
   - Deleting a resume removes database records and deletes the stored binary from S3/MinIO or local object storage.

### 3. 9-Category General ATS Readiness Engine
Evaluates resume quality independently of job descriptions (`backend/app/services/resume/ats_analyzer.py`) on a **0–100** scale:

| Category | Key | Weight | What It Checks |
| :--- | :--- | :---: | :--- |
| Contact Information Completeness | `contact_completeness` | 10% | Name, email, phone, location, profile links, header-trapped contact penalty |
| Resume Structure | `resume_structure` | 12% | Standard ATS headings, page length, consistent role date ranges |
| Section Completeness | `section_completeness` | 12% | Summary, Work Experience, Education, Skills, Projects/Certifications |
| Keyword Relevance | `keyword_relevance` | 12% | Recognized technical & domain vocabulary density |
| Experience Descriptions | `experience_descriptions` | 14% | Bullet formatting, strong action verbs, passive phrase detection |
| Achievement Quality | `achievement_quality` | 14% | Quantified outcomes (%, $, scale, throughput) |
| Skills Presentation | `skills_presentation` | 10% | Skill inventory size & corroboration in experience/projects |
| Formatting & Readability | `formatting_readability` | 8% | Selectable text check, single-column flow, tables, word count balance |
| Spelling & Grammar | `spelling_grammar` | 8% | Common typos, first-person pronouns, duplicate words |

### 4. Executive Dark-Navy SaaS Frontend (`frontend/`)
All 7 main navigation modules are live inside the authenticated dashboard shell:
1. **Overview (`/dashboard`)** — KPI strip, active resume score gauge, 9-category chart, quick navigation cards.
2. **Resume Analyzer (`/dashboard/resumes` & `/dashboard/resumes/[id]`)** — Drag-and-drop uploader, resume library, version history, Recharts 9-category breakdown, formatting hazard warnings, prioritized recommendations, and structured 11-domain profile inspector.
3. **Job Discovery (`/dashboard/jobs`)** — Search & filter bar + authorized provider registry status (no fake listings).
4. **Job Match (`/dashboard/matches`)** — Transparent 7-dimension scoring rubric inspector (ready for Phase 4 matching).
5. **Resume Improver (`/dashboard/improver`)** — Grounded improvement workflow overview (ready for Phase 5 diffs & export).
6. **Applications Tracker (`/dashboard/applications`)** — 7-stage tracker (`interested`, `saved`, `applied`, `assessment`, `interview`, `rejected`, `offer`) with live CRUD and status history.
7. **Profile & Settings (`/dashboard/settings`)** — Editable career identity, links, target roles/locations, workplace preference, and compensation target.

---

## Repository Structure

```text
ATS-Parser/
├── .github/workflows/ci.yml        # Automated backend lint/migration/pytest + frontend typecheck/build
├── docker-compose.yml              # Postgres (pgvector), Redis, MinIO, FastAPI, Celery Worker/Beat, Next.js
├── .env.example                    # Environment variable template (safe to commit)
├── docs/
│   ├── ARCHITECTURE.md             # System topology, security model, folder layout
│   ├── DATABASE_SCHEMA.md          # Complete 15-table ERD & column specifications
│   ├── API_CONTRACTS.md            # Versioned /api/v1 request/response contracts
│   └── UI_ARCHITECTURE_AND_ROADMAP.md
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml              # Dependencies, Ruff & Pytest configuration
│   ├── alembic.ini
│   ├── alembic/versions/           # 0001_initial_schema.py (15 tables + HNSW pgvector indexes)
│   ├── app/
│   │   ├── main.py                 # FastAPI factory, CORS, security headers, /health
│   │   ├── core/                   # config, database, security, rate_limit, logging
│   │   ├── models/                 # SQLAlchemy 2.0 ORM models (15 tables)
│   │   ├── schemas/                # Pydantic v2 contracts
│   │   ├── api/v1/                 # auth, profile, resumes, jobs, matches, applications
│   │   ├── services/
│   │   │   ├── ai/                 # Unified Gemini / OpenAI / Groq / heuristic gateway
│   │   │   ├── resume/             # validator, parser, extractor, ats_analyzer
│   │   │   └── storage/            # S3/MinIO + isolated local object storage
│   │   └── worker/                 # Celery app, Beat schedule & background tasks
│   └── tests/                      # Auth, resume pipeline, security upload & real-sample tests
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   └── src/
│       ├── app/                    # Landing, /login, /register, and 7 /dashboard routes
│       ├── components/             # ui (shadcn-style), layout, resume (charts, uploader, profile)
│       ├── lib/                    # Typed API client, auth context, formatters
│       └── types/                  # TypeScript interfaces mirroring backend schemas
└── resume_parser.py                # Legacy Week 1 CLI prototype (kept for reference)
```

---

## Database Schema (15 Core Tables)

All tables use UUID primary keys, timezone-aware timestamps, foreign key cascades, and indexes:

- **Users & Auth**: `users`, `user_profiles`
- **Resumes & AI Analysis**: `resumes`, `resume_versions` (`embedding VECTOR(1536)`), `resume_skills`, `resume_recommendations`
- **Job Aggregation**: `companies`, `job_sources` (pre-seeded with Greenhouse, Lever, Ashby, Adzuna, Remotive, Wellfound), `jobs` (`embedding VECTOR(1536)`), `job_skills`, `saved_jobs`
- **Matching**: `job_matches`, `match_explanations`
- **Application Tracking**: `applications`, `application_notes`

See [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for full column definitions and the ER diagram.

---

## API Endpoints Summary (`/api/v1`)

| Domain | Method & Path | Description |
| :--- | :--- | :--- |
| **Health** | `GET /api/v1/health` | Service status, active AI provider, storage backend |
| **Auth** | `POST /api/v1/auth/register` | Register account + initialize profile |
| **Auth** | `POST /api/v1/auth/login` | Authenticate & receive JWT bearer token |
| **Auth** | `GET /api/v1/auth/me` | Get authenticated user & profile |
| **Profile** | `GET/PATCH /api/v1/profile` | Read or update career preferences |
| **Resumes** | `POST /api/v1/resumes/upload` | Upload PDF/DOCX, validate, parse, extract & score |
| **Resumes** | `GET /api/v1/resumes` | List user's resumes |
| **Resumes** | `GET /api/v1/resumes/{id}` | Full resume details, structured profile & versions |
| **Resumes** | `POST /api/v1/resumes/{id}/analyze` | Re-run extraction & ATS readiness analysis |
| **Resumes** | `GET /api/v1/resumes/{id}/report` | Dedicated 9-category General ATS Readiness report |
| **Resumes** | `PATCH /api/v1/resumes/{id}` | Rename resume or toggle primary status |
| **Resumes** | `DELETE /api/v1/resumes/{id}` | Permanently delete DB rows & stored binaries |
| **Jobs** | `GET /api/v1/jobs/sources` | List configured authorized job sources |
| **Jobs** | `GET /api/v1/jobs` | Search & filter ingested jobs |
| **Jobs** | `GET /api/v1/jobs/{id}` | Detailed normalized job record |
| **Jobs** | `POST /api/v1/jobs/{id}/save` | Bookmark a job |
| **Matches** | `GET /api/v1/matches/config` | Inspect scoring weights & transparency notice |
| **Matches** | `GET /api/v1/matches` | List historical match evaluations |
| **Matches** | `GET /api/v1/matches/{id}` | Detailed match score breakdown & explanation |
| **Recommendations** | `GET /api/v1/recommendations` | List resume improvement suggestions |
| **Applications** | `GET/POST /api/v1/applications` | List or create tracked applications |
| **Applications** | `PATCH/DELETE /api/v1/applications/{id}` | Update status/dates (with history) or delete |

Interactive OpenAPI docs are available locally at **`http://localhost:8000/docs`**.

---

## Environment Variables

Copy `.env.example` to `.env` (never commit `.env`—it is git-ignored):

| Variable | Default / Example | Purpose |
| :--- | :--- | :--- |
| `SECRET_KEY` | *(required in prod)* | JWT signing secret (min 16 chars; use 64+ random chars in production) |
| `DATABASE_URL` | `postgresql+psycopg://...` or `sqlite:///...` | Database connection string (`pgvector` auto-enabled on PostgreSQL) |
| `STORAGE_BACKEND` | `local` / `s3` | Use `s3` with MinIO/AWS S3 in Docker/production |
| `AI_PROVIDER` | `auto` / `gemini` / `openai` / `groq` / `heuristic` | Selects structured extraction & embedding provider |
| `GEMINI_API_KEY` | *(optional)* | Enables live Gemini extraction (`gemini-3.5-flash`) & embeddings (`gemini-embedding-001`) |
| `OPENAI_API_KEY` | *(optional)* | Enables live OpenAI extraction & embeddings |
| `GROQ_API_KEY` | *(optional)* | Enables live Groq extraction |
| `MAX_UPLOAD_SIZE_MB` | `10` | Upload size cap enforced at validation time |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000/api/v1` | Backend API base URL for the Next.js frontend (no secrets) |

---

## Getting Started

### Option A: Docker Compose (Recommended — Full Stack)

1. Create your environment file:
   ```powershell
   Copy-Item .env.example .env
   ```
   *(Update `SECRET_KEY` and optionally add your `GEMINI_API_KEY` or `OPENAI_API_KEY`.)*
2. Start all services:
   ```powershell
   docker compose up --build
   ```
3. Access the running stack:
   - **Frontend App**: http://localhost:3000
   - **FastAPI Docs**: http://localhost:8000/docs
   - **MinIO Console**: http://localhost:9001

### Option B: Standalone Local Development (Without Docker)

**Backend:**
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip.exe install -e ".[dev]"
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

**Frontend (new terminal):**
```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:3000, register an account, and upload a PDF or DOCX resume inside **Resume Analyzer**.

---

## Testing, Linting & CI

GitHub Actions (`.github/workflows/ci.yml`) automatically runs on every push/PR to `main`:

**Backend checks:**
```powershell
cd backend
.\.venv\Scripts\ruff.exe check --config pyproject.toml app tests
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\pytest.exe -v
```

**Frontend checks:**
```powershell
cd frontend
npm run typecheck
npm run build
```

---

## Documentation Links

- [System Architecture](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [REST API Contracts](docs/API_CONTRACTS.md)
- [UI Architecture & 7-Phase Roadmap](docs/UI_ARCHITECTURE_AND_ROADMAP.md)

---

## Notes & Disclaimer

- Match and ATS readiness scores are transparent analytical estimates designed to help candidates improve resume clarity and evaluate role alignment—they do **not** represent the proprietary internal scoring systems of Greenhouse, Lever, Ashby, Workday, or any employer.
- The original Week 1 CLI prototype (`resume_parser.py`) is retained in the root directory for historical reference.
