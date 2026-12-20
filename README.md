# TalentLens

TalentLens is a full-stack career workspace for analyzing resumes, understanding applicant tracking system (ATS) readiness, and tracking job applications. It turns PDF and DOCX resumes into structured profiles and explains the results through a visual dashboard.

## What you can explore

- **Resume Analyzer** — Upload a resume, review its extracted information, and see a 0–100 readiness score with a breakdown across nine categories.
- **Actionable feedback** — Review formatting observations and suggestions for improving resume content.
- **Resume library** — Browse uploaded resumes and their analysis reports.
- **Application Tracker** — Create applications, update their stages, and keep track of status history.
- **Career profile** — Maintain target roles, locations, and work preferences.

The dashboard also includes views for job discovery, match explanations, and resume improvement. These areas have interface and API foundations, with automated job ingestion, match generation, and editable rewrite/export workflows still planned.

## How the analysis works

1. Upload a PDF or DOCX in the dashboard.
2. The backend extracts document text and structure and builds a structured resume profile.
3. The readiness analyzer evaluates categories such as section completeness, formatting, experience descriptions, and achievement quality.
4. The dashboard displays the score breakdown and feedback.

Readiness scores are estimates produced by TalentLens. They do not represent an employer's proprietary ATS ranking or guarantee an interview.

## Run locally

### Docker Compose

Install Docker with Compose, then run from the repository root.

```powershell
Copy-Item .env.example .env
docker compose up --build
```

Open [TalentLens](http://localhost:3000) and register an account. Upload a sample resume from **Resume Analyzer** to explore the report.

- [API documentation](http://localhost:8000/docs)
- [MinIO console](http://localhost:9001)

The Compose stack includes the frontend, API, PostgreSQL with pgvector, Redis, MinIO, and Celery services. Optional AI provider credentials can be configured in the local environment file. The backend also supports a heuristic provider.

### Without Docker

For local development, use Python 3.11 or newer and Node.js with npm. If you copied the Compose environment file, its database URL points to PostgreSQL. For standalone development, set `DATABASE_URL` to a local SQLite URL in the backend terminal before running migrations.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
$env:DATABASE_URL = "sqlite:///./talentlens_dev.db"
.\.venv\Scripts\alembic.exe upgrade head
.\.venv\Scripts\uvicorn.exe app.main:app --reload --port 8000
```

In a second terminal from the repository root.

```powershell
cd frontend
npm ci
npm run dev
```

Visit [http://localhost:3000](http://localhost:3000). The frontend defaults to the API at `http://localhost:8000/api/v1`.

## Technology

| Layer | Tools |
| --- | --- |
| Frontend | Next.js, React, TypeScript, Tailwind CSS, Recharts |
| Backend | FastAPI, Pydantic, SQLAlchemy, Alembic |
| Resume processing | PyMuPDF, python-docx, configurable AI providers and heuristic extraction |
| Data and background work | PostgreSQL, pgvector, SQLite for local development, Redis, Celery, MinIO/S3 |
| Testing | pytest, Ruff, TypeScript, Next.js build |

## Project layout

```text
backend/          FastAPI application, data models, processing services and tests
frontend/         Next.js dashboard and typed API client
docs/             Architecture, database schema, API contracts and roadmap
docker-compose.yml
.env.example      Local configuration template
resume_parser.py  Earlier command-line prototype
```

## Verify changes

From the repository root, with the backend virtual environment installed.

```powershell
cd backend
.\.venv\Scripts\ruff.exe check app tests
.\.venv\Scripts\pytest.exe -v
```

From the frontend directory.

```powershell
npm run typecheck
npm run build
```

## Project status

The core resume upload, parsing, readiness reporting, account profiles, and application tracking are implemented. Job browsing and match-report interfaces are present, with automated provider synchronization and match generation on the roadmap. The resume improver currently presents the planned workflow.

## Further reading

- [Architecture](docs/ARCHITECTURE.md)
- [Database schema](docs/DATABASE_SCHEMA.md)
- [API contracts](docs/API_CONTRACTS.md)
- [UI architecture and roadmap](docs/UI_ARCHITECTURE_AND_ROADMAP.md)
