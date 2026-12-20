from collections.abc import Generator
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()


def _build_engine_kwargs(db_url: str) -> dict[str, Any]:
    if db_url.startswith("sqlite"):
        if db_url.startswith("sqlite:///") and ":memory:" not in db_url:
            sqlite_file = Path(db_url.replace("sqlite:///", "", 1))
            sqlite_file.parent.mkdir(parents=True, exist_ok=True)
        return {"connect_args": {"check_same_thread": False}}
    return {
        "pool_pre_ping": True,
        "pool_size": 10,
        "max_overflow": 20,
    }


engine = create_engine(settings.database_url, **_build_engine_kwargs(settings.database_url))

if settings.database_url.startswith("sqlite"):

    @event.listens_for(engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection: Any, _connection_record: Any) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


def init_database() -> None:
    """Initialize pgvector extension (on PostgreSQL), create schema if needed, and seed job sources."""
    from app.models import Base
    from app.models.job import JobSource

    if settings.is_postgres:
        with engine.begin() as conn:
            conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))

    Base.metadata.create_all(bind=engine)

    # Ensure official authorized job source registry entries exist
    default_sources = [
        ("greenhouse", "Greenhouse Job Board API", "ats_public_api", 60),
        ("lever", "Lever Postings API", "ats_public_api", 60),
        ("ashby", "Ashby Public Job Posting API", "ats_public_api", 60),
        ("adzuna", "Adzuna Official Job Search API", "aggregator_api", 30),
        ("remotive", "Remotive Public Remote Jobs API", "authorized_feed", 30),
        ("wellfound", "Wellfound / Partner Startup Feed", "authorized_feed", 30),
    ]
    with SessionLocal() as db:
        existing_keys = {row[0] for row in db.query(JobSource.provider_key).all()}
        added = False
        for key, display_name, source_type, rpm in default_sources:
            if key not in existing_keys:
                db.add(
                    JobSource(
                        provider_key=key,
                        display_name=display_name,
                        source_type=source_type,
                        is_enabled=True,
                        rate_limit_per_minute=rpm,
                    )
                )
                added = True
        if added:
            db.commit()


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
