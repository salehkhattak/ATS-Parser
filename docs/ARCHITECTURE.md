# System Architecture — AI-Powered ATS Resume Analyzer & Job Intelligence Platform

## 1. Architectural Vision & Core Principles

The platform is engineered as a modular, multi-tenant, production-oriented SaaS application divided into strictly decoupled layers:

1. **Presentation Layer (`frontend/`)**: Next.js (App Router) + React + TypeScript + Tailwind CSS + shadcn/ui + Recharts. Implements a dark-navy executive SaaS design system with zero client-side AI secret exposure.
2. **API & Domain Layer (`backend/app/`)**: FastAPI REST service (`/api/v1`) using clean architecture—thin HTTP routers, typed Pydantic v2 contracts, modular domain services, and SQLAlchemy 2.0 repositories.
3. **Document & AI Intelligence Layer (`backend/app/services/`)**:
   - **Document Processor**: Deterministic PDF (`PyMuPDF`) and DOCX (`python-docx`) structural parser with layout hazard detection and malicious-file sanitization.
   - **AI Provider Gateway**: Unified interface supporting **OpenAI** and **Google Gemini** (plus OpenAI-compatible providers such as Groq) for structured JSON extraction, embeddings, job requirement parsing, and grounded recommendations, backed by deterministic NLP heuristics when external LLM keys are omitted in offline/CI environments.
   - **ATS Readiness Engine**: Evaluates general resume quality across 9 rubric categories, kept strictly separate from job-specific matching.
   - **Hybrid Job Matching Engine**: Combines exact skill intersection, `pgvector` semantic similarity, qualification checks, experience relevance, responsibility alignment, and keyword coverage using configurable transparent weights (30/20/15/10/10/10/5).
4. **Asynchronous Task & Ingestion Layer (`backend/app/worker/`)**: Celery workers + Celery Beat backed by Redis for scheduled job ingestion across authorized provider adapters (Greenhouse, Lever, Ashby, Adzuna, Remotive, Wellfound/partner feeds), deduplication, job expiration, and background embedding generation.
5. **Persistence & Storage Layer**:
   - **PostgreSQL 16 + `pgvector`**: Primary relational store and vector similarity index.
   - **S3-Compatible Object Storage (MinIO / AWS S3)**: Private, user-isolated bucket storage for uploaded PDF/DOCX binaries and exported resume artifacts.
   - **Redis 7**: Celery message broker, result backend, and sliding-window API rate-limiting store.

### Non-Negotiable Integrity & Trust Guarantees
- **Zero Fabricated Jobs**: Only real jobs fetched from authorized public/licensed APIs and feeds are stored. Collection timestamps (`collected_at`) are always separated from source posting dates (`posted_at`).
- **Zero Hallucinated Candidate Claims**: Extraction and resume improvement prompts enforce strict grounding against the candidate's uploaded resume text. Suggestions never invent employers, metrics, degrees, certifications, or unconfirmed skills.
- **Transparent Compatibility Scoring**: Scores are explicitly presented as *Estimated Compatibility Scores* computed by our transparent hybrid rubric—never misrepresented as proprietary internal scores of Greenhouse, Lever, Ashby, or Workday.

---

## 2. High-Level System Topology

```mermaid
flowchart TB
    subgraph Client["Client Browser"]
        UI["Next.js + TypeScript + shadcn/ui + Recharts"]
    end

    subgraph Edge["API & Application Tier"]
        API["FastAPI (/api/v1)\nAuth • Validation • Rate Limiting"]
        Worker["Celery Worker\nParsing • Ingestion • Embeddings"]
        Beat["Celery Beat\nScheduled Job Sync & Expiration"]
    end

    subgraph Data["Persistence & Infrastructure Tier"]
        PG[("PostgreSQL 16 + pgvector\nRelational + Vector Store")]
        Redis[("Redis 7\nBroker • Cache • Rate Limits")]
        S3[("S3 / MinIO Object Storage\nEncrypted Resume Binaries")]
    end

    subgraph External["Authorized External Services"]
        LLM["OpenAI API / Google Gemini API\nStructured LLM + Embeddings"]
        Boards["Official Job APIs\nGreenhouse • Lever • Ashby • Adzuna • Remotive"]
    end

    UI <-->|"HTTPS / JSON + JWT"| API
    API --> PG
    API --> Redis
    API --> S3
    API --> LLM
    Beat --> Redis
    Redis --> Worker
    Worker --> PG
    Worker --> S3
    Worker --> LLM
    Worker --> Boards
```

---

## 3. Complete Repository Folder Structure

```text
project/
├── .github/
│   └── workflows/
│       └── ci.yml                          # Automated linting, typechecking, unit & integration tests
├── backend/
│   ├── alembic/
│   │   ├── versions/                       # Versioned PostgreSQL + pgvector migrations
│   │   └── env.py
│   ├── alembic.ini
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                         # FastAPI app factory, CORS, security headers, exception handlers
│   │   ├── core/
│   │   │   ├── config.py                   # Pydantic Settings (env-based configuration)
│   │   │   ├── database.py                 # SQLAlchemy 2.0 engine, session management, pgvector setup
│   │   │   ├── security.py                 # Password hashing (bcrypt), JWT creation/verification
│   │   │   ├── rate_limit.py               # Sliding-window API rate limiter (Redis + in-memory fallback)
│   │   │   └── logging.py                  # Structured PII-safe logging configuration
│   │   ├── models/                         # SQLAlchemy ORM entities (15 normalized tables)
│   │   │   ├── __init__.py
│   │   │   ├── base.py                     # Declarative base, UUID/timestamp mixins, Vector type adapter
│   │   │   ├── user.py                     # User, UserProfile
│   │   │   ├── resume.py                   # Resume, ResumeVersion, ResumeSkill, ResumeRecommendation
│   │   │   ├── job.py                      # Company, JobSource, Job, JobSkill, SavedJob
│   │   │   ├── match.py                    # JobMatch, MatchExplanation
│   │   │   └── application.py              # Application, ApplicationNote
│   │   ├── schemas/                        # Typed Pydantic v2 request/response schemas
│   │   │   ├── auth.py
│   │   │   ├── user.py
│   │   │   ├── resume.py
│   │   │   ├── job.py
│   │   │   ├── match.py
│   │   │   ├── recommendation.py
│   │   │   └── application.py
│   │   ├── api/
│   │   │   ├── deps.py                     # Auth guard (get_current_user), DB session dependency
│   │   │   └── v1/
│   │   │       ├── router.py               # Central /api/v1 router aggregator
│   │   │       ├── auth.py                 # /auth/register, /auth/login, /auth/me
│   │   │       ├── profile.py              # /profile GET & PATCH
│   │   │       ├── resumes.py              # /resumes upload, list, detail, analyze, report, delete
│   │   │       ├── jobs.py                 # /jobs search/filter, detail, sources, save
│   │   │       ├── matches.py              # /matches/analyze, list, detail
│   │   │       ├── recommendations.py      # /resumes/{id}/improve, /recommendations
│   │   │       └── applications.py         # /applications CRUD + timeline analytics
│   │   ├── services/
│   │   │   ├── storage/
│   │   │   │   └── object_store.py         # S3-compatible (boto3) + isolated local storage adapter
│   │   │   ├── resume/
│   │   │   │   ├── validator.py            # Magic-byte, MIME, size, macro/zip-bomb & PDF action checks
│   │   │   │   ├── parser.py               # PyMuPDF + python-docx text, metadata & layout extractor
│   │   │   │   ├── extractor.py            # LLM + deterministic structured JSON resume extractor
│   │   │   │   ├── ats_analyzer.py         # 9-category ATS readiness scoring & diagnostic engine
│   │   │   │   └── exporter.py             # Improved resume PDF & DOCX generator (Phase 5)
│   │   │   ├── ai/
│   │   │   │   ├── provider.py             # OpenAI / Gemini / Groq unified structured LLM & embeddings client
│   │   │   │   └── prompts.py              # Strict zero-hallucination system & schema prompts
│   │   │   ├── jobs/
│   │   │   │   ├── base_adapter.py         # Abstract JobProviderAdapter contract + retry/rate-limiter
│   │   │   │   ├── normalizer.py           # Canonical schema normalization & content-hash deduplication
│   │   │   │   └── adapters/               # Greenhouse, Lever, Ashby, Adzuna, Remotive, Wellfound
│   │   │   ├── matching/
│   │   │   │   └── engine.py               # Hybrid 7-dimension weighted matching & explanation service
│   │   │   └── improver/
│   │   │       └── engine.py               # Grounded bullet rewriter & diff generator
│   │   └── worker/
│   │       ├── celery_app.py               # Celery configuration & Beat schedule
│   │       └── tasks.py                    # Async resume indexing, job ingestion, expiration tasks
│   └── tests/
│       ├── conftest.py                     # Isolated test DB, sample PDF/DOCX builders, auth fixtures
│       ├── test_auth.py                    # Registration, login, JWT isolation, rate limit tests
│       ├── test_resume_pipeline.py         # File security, PyMuPDF/DOCX parsing, extraction, 9-cat ATS score
│       └── fixtures/                       # Deterministic sample resumes & mocked provider payloads
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── tsconfig.json
│   ├── next.config.ts
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx                  # Root typography, dark-navy theme, AuthProvider
│   │   │   ├── page.tsx                    # Executive SaaS landing entry
│   │   │   ├── (auth)/
│   │   │   │   ├── login/page.tsx
│   │   │   │   └── register/page.tsx
│   │   │   └── dashboard/
│   │   │       ├── layout.tsx              # Authenticated app shell (7-item sidebar + top command bar)
│   │   │       ├── page.tsx                # 1. Overview
│   │   │       ├── resumes/
│   │   │       │   ├── page.tsx            # 2. Resume Analyzer (Upload + Library + Instant Analysis)
│   │   │       │   └── [id]/page.tsx       # Detailed 9-Category ATS Report & Structured Profile Inspector
│   │   │       ├── jobs/page.tsx           # 3. Job Discovery Marketplace
│   │   │       ├── matches/page.tsx        # 4. Job Match Analysis Workspace
│   │   │       ├── improver/page.tsx       # 5. AI Resume Improver (Before/After Diffs)
│   │   │       ├── applications/page.tsx   # 6. Applications Tracker
│   │   │       └── settings/page.tsx       # 7. Profile & Settings
│   │   ├── components/
│   │   │   ├── ui/                         # shadcn/ui primitives (Button, Card, Badge, Tabs, Progress, etc.)
│   │   │   ├── layout/                     # Sidebar, Topbar, ProtectedGate
│   │   │   ├── resume/                     # DropzoneUploader, ScoreGauge, CategoryRadarChart, StructuredView
│   │   │   └── charts/                     # Recharts data visualizations
│   │   ├── lib/
│   │   │   ├── api.ts                      # Typed API client with automatic JWT header injection
│   │   │   ├── auth-context.tsx            # Session state & route protection
│   │   │   └── utils.ts                    # Class helpers & formatting utilities
│   │   └── types/
│   │       └── api.ts                      # Strict TypeScript interfaces mirroring backend Pydantic schemas
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATABASE_SCHEMA.md
│   ├── API_CONTRACTS.md
│   └── UI_ARCHITECTURE_AND_ROADMAP.md
├── legacy/                                 # Preserved initial CLI prototype reference (resume_parser.py kept intact)
├── docker-compose.yml                      # Full reproducible stack: Postgres(pgvector), Redis, MinIO, API, Worker, Web
├── .env.example                            # Documented environment variable template
└── README.md                               # Setup, architecture overview, local & production deployment guide
```

---

## 4. Security & Privacy Architecture

1. **Authentication & Session Security**:
   - Passwords hashed with `bcrypt` (work factor 12) using constant-time verification.
   - Stateless signed JWT access tokens (`HS256`/`RS256` ready) with short expiration (`ACCESS_TOKEN_EXPIRE_MINUTES`) plus refresh support.
2. **Row-Level Ownership Isolation**:
   - Every query accessing `Resumes`, `ResumeVersions`, `JobMatches`, `ResumeRecommendations`, `SavedJobs`, `Applications`, or `ApplicationNotes` scopes strictly by `user_id == current_user.id`. Cross-tenant IDs return `404 Not Found` to prevent resource enumeration.
3. **Malicious Document Upload Protection**:
   - Strict 10 MB upload ceiling enforced at stream read time.
   - Magic-byte verification (`%PDF-` for PDF; ZIP signature + OOXML `[Content_Types].xml` validation for DOCX).
   - Rejects macro-enabled Office files (`.docm`, `vbaProject.bin`), DOCX zip-bombs (uncompressed size > 50 MB or compression ratio > 100x), and PDFs containing `/JS`, `/JavaScript`, or `/Launch` action dictionaries.
4. **PII-Safe Logging & Complete Deletion**:
   - Application logs record document UUIDs, byte sizes, processing durations, and error codes—never raw resume text, candidate phone numbers, or API keys.
   - `DELETE /api/v1/resumes/{id}` atomically purges database rows (cascading versions, skills, matches, recommendations) and deletes the object from S3/storage.
