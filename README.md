# TalentLens — AI-Powered ATS Resume Analyzer & Job Intelligence Platform

A full-stack, production-oriented SaaS platform combining an **AI-powered ATS Resume Analyzer**, **Authorized Multi-Source Job Aggregation Engine**, **Transparent Hybrid Job Matching System**, **Grounded Resume Improver**, and **Career Application Tracker**.

---

## Documentation Index

- [System Architecture & Folder Structure](docs/ARCHITECTURE.md)
- [Database Schema (PostgreSQL 16 + `pgvector`, 15 Tables)](docs/DATABASE_SCHEMA.md)
- [REST API Contracts (`/api/v1`)](docs/API_CONTRACTS.md)
- [UI Design System, Page Hierarchy & 7-Phase Roadmap](docs/UI_ARCHITECTURE_AND_ROADMAP.md)

---

## Technology Stack

- **Frontend**: Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS, `shadcn/ui` primitives, Recharts, Lucide Icons
- **Backend**: Python 3.12, FastAPI, Pydantic v2, SQLAlchemy 2.0, Alembic
- **Database & Vector Search**: PostgreSQL 16 + `pgvector` (with seamless SQLite fallback for local standalone testing)
- **Document & AI Pipeline**: `PyMuPDF` (`fitz`), `python-docx`, OpenAI API / Google Gemini API / Groq API + deterministic grounded NLP fallback
- **Infrastructure**: Docker, Docker Compose, Redis 7, Celery + Celery Beat, MinIO (S3-compatible object storage), GitHub Actions CI

---

## Quick Start (Docker Compose — Full Production Topology)

1. Copy `.env.example` to `.env` and set a strong `SECRET_KEY` (and optional `OPENAI_API_KEY` or `GEMINI_API_KEY`):
   ```powershell
   Copy-Item .env.example .env
   ```
2. Launch PostgreSQL (`pgvector`), Redis, MinIO S3 storage, FastAPI backend, Celery worker/beat, and Next.js frontend:
   ```powershell
   docker compose up --build
   ```
3. Open:
   - **Web Application**: http://localhost:3000
   - **OpenAPI / Swagger UI**: http://localhost:8000/docs
   - **MinIO Object Console**: http://localhost:9001

---

## Standalone Local Development (Without Docker)

### 1. Backend (`backend/`)
```powershell
cd backend
uv sync --all-extras
uv run alembic upgrade head
uv run uvicorn app.main:app --reload --port 8000
```

Run backend linter & test suite:
```powershell
cd backend
uv run ruff check app tests
uv run pytest -v
```

### 2. Frontend (`frontend/`)
```powershell
cd frontend
npm install
npm run dev
```

---

## Current Implementation Status

- **Phase 1 (Project Foundation) — Completed**:
  - Modular repository structure (`backend/`, `frontend/`, `docs/`, `.github/workflows/ci.yml`, `docker-compose.yml`).
  - Complete 15-table relational + `pgvector` schema & Alembic migration (`0001_initial_schema`).
  - Bcrypt password hashing, JWT authentication (`/register`, `/login`, `/me`), user profile management, sliding-window rate limiting, PII-redacted logging, and S3/local object storage.
  - Executive dark-navy Next.js design system and 7-module authenticated workspace shell.
- **Phase 2 (Resume Intelligence) — Completed**:
  - Strict `.pdf` and `.docx` upload validator (magic-byte check, size cap, macro/zip-bomb/XXE rejection, PDF `/JavaScript` & `/Launch` blocking).
  - Structural document parser (`PyMuPDF` + `python-docx`) with layout, multi-column, table, and header-trapped contact diagnostics.
  - Structured JSON candidate profile extraction across all 11 candidate domains + skill corroboration (`evidenced_in_experience`).
  - 9-category General ATS Readiness Engine strictly separated from job-specific compatibility scoring, rendered with Recharts visualizations and user-controlled permanent deletion.
- **Phases 3–7**: Ready to proceed sequentially (Job Ingestion Adapters -> Hybrid Matching Engine -> AI Resume Improver & PDF/DOCX Exporter -> Application Analytics -> E2E Hardening).

> **Note**: The initial CLI prototype (`resume_parser.py`) remains preserved in the root directory for historical reference.
