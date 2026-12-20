import io
import os
from collections.abc import Generator
from pathlib import Path

import pymupdf
import pytest
from docx import Document
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

os.environ["APP_ENV"] = "test"
os.environ["SECRET_KEY"] = "test-only-super-secret-jwt-signing-key-64-characters-long-12345"
os.environ["AI_PROVIDER"] = "heuristic"
os.environ["STORAGE_BACKEND"] = "local"

from app.core.config import get_settings  # noqa: E402
from app.core.database import get_db  # noqa: E402
from app.core.rate_limit import rate_limiter  # noqa: E402
from app.main import app  # noqa: E402
from app.models import Base  # noqa: E402


@pytest.fixture()
def test_storage_dir(tmp_path: Path) -> Path:
    storage_dir = tmp_path / "object_store"
    storage_dir.mkdir(parents=True, exist_ok=True)
    settings = get_settings()
    settings.local_storage_path = str(storage_dir)
    return storage_dir


@pytest.fixture()
def db_session(test_storage_dir: Path) -> Generator[Session, None, None]:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(
        bind=test_engine, autocommit=False, autoflush=False, expire_on_commit=False
    )
    Base.metadata.create_all(bind=test_engine)
    rate_limiter.reset()

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def _override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def sample_pdf_bytes() -> bytes:
    """Generates a realistic single-column software engineer resume PDF via PyMuPDF."""
    doc = pymupdf.open()
    page = doc.new_page(width=612, height=792)
    resume_lines = [
        "Alex Mercer",
        "San Francisco, CA | alex.mercer@example.com | +1 (415) 555-0148 | https://linkedin.com/in/alexmercer | https://github.com/alexmercer",
        "",
        "Professional Summary",
        "Senior Backend and Platform Engineer with 6 years of professional experience building distributed microservices, cloud infrastructure, and automated CI/CD pipelines across high-throughput SaaS platforms.",
        "",
        "Work Experience",
        "Senior Software Engineer at CloudScale Systems   Jan 2022 - Present",
        "- Architected Python and FastAPI microservices backed by PostgreSQL and Redis serving 150,000+ requests per minute with 99.98% availability.",
        "- Automated multi-region Kubernetes deployments with Terraform and GitHub Actions, reducing release lead time by 64%.",
        "- Optimized vector and relational query plans in PostgreSQL, cutting p95 API latency by 42%.",
        "",
        "Software Engineer at DataPulse Inc   Jun 2019 - Dec 2021",
        "- Built asynchronous ETL and document ingestion workers using Python, Celery, Docker, and AWS S3 processing 1,200,000+ documents monthly.",
        "- Implemented automated integration test suites with Pytest, increasing deployment confidence and reducing production regressions by 38%.",
        "",
        "Technical Skills",
        "Python, TypeScript, SQL, FastAPI, React, Next.js, PostgreSQL, pgvector, Redis, AWS, Kubernetes, Docker, Terraform, GitHub Actions, Celery",
        "",
        "Projects",
        "Distributed Job Telemetry Engine | https://github.com/alexmercer/telemetry",
        "- Engineered open-source event streaming service in Python and Kafka handling 25,000+ events/sec.",
        "",
        "Education",
        "University of California, Berkeley - B.S. in Computer Science, 2019 (GPA: 3.8/4.0)",
        "",
        "Certifications",
        "AWS Certified Solutions Architect - Amazon Web Services",
    ]
    y = 44.0
    for idx, line in enumerate(resume_lines):
        fontsize = 15 if idx == 0 else 9.5
        if line:
            page.insert_text((44, y), line, fontsize=fontsize)
        y += 15.0 if line else 8.0

    pdf_bytes = doc.tobytes()
    doc.close()
    return pdf_bytes


@pytest.fixture()
def sample_docx_bytes() -> bytes:
    """Generates a realistic DOCX resume via python-docx."""
    doc = Document()
    doc.add_paragraph("Maya Lin")
    doc.add_paragraph(
        "Seattle, WA | maya.lin@example.com | (206) 555-0189 | https://linkedin.com/in/mayalin"
    )
    doc.add_paragraph("Professional Summary")
    doc.add_paragraph(
        "Full-Stack Engineer with 4 years of experience delivering TypeScript, React, Next.js, and Python cloud applications."
    )
    doc.add_paragraph("Work Experience")
    doc.add_paragraph("Full-Stack Engineer at Horizon Labs | Mar 2021 - Present")
    doc.add_paragraph(
        "• Developed Next.js and FastAPI analytics workflows that increased customer activation by 31%."
    )
    doc.add_paragraph(
        "• Containerized services with Docker and deployed to AWS ECS using GitHub Actions CI/CD."
    )
    doc.add_paragraph("Skills")
    doc.add_paragraph("TypeScript, Python, React, Next.js, FastAPI, PostgreSQL, Docker, AWS, Git")
    doc.add_paragraph("Education")
    doc.add_paragraph("University of Washington — B.S. Computer Science, 2021")

    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()
