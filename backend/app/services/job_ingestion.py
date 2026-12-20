"""Import public Greenhouse job boards into the local job index."""
import hashlib
import html
import re
from datetime import datetime
from html.parser import HTMLParser

import httpx

from app.models.base import utc_now
from app.models.job import Company, Job, JobSource


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain_text(value: str) -> str:
    parser = TextExtractor()
    parser.feed(html.unescape(value))
    return " ".join(" ".join(parser.parts).split())


# Public employer boards. Each board is synchronized independently.
BOARDS = ("stripe", "airbnb", "figma")


def sync_board(db, token: str) -> int:
    url = f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs"
    response = httpx.get(url, params={"content": "true"}, timeout=45)
    response.raise_for_status()
    rows = response.json()["jobs"]
    source = db.query(JobSource).filter_by(provider_key="greenhouse").first()
    if source is None:
        source = JobSource(provider_key="greenhouse", display_name="Greenhouse", source_type="greenhouse")
        db.add(source)
        db.flush()
    company = db.query(Company).filter_by(slug=token).first()
    if company is None:
        company = Company(name=token.title(), slug=token)
        db.add(company)
        db.flush()
    now = utc_now()
    seen = set()
    for row in rows:
        if not row.get("absolute_url") or not row.get("title"):
            continue
        external_id = f"{token}:{row['id']}"
        seen.add(external_id)
        job = db.query(Job).filter_by(source_id=source.id, external_job_id=external_id).first()
        if job is None:
            job = Job(source_id=source.id, company_id=company.id, external_job_id=external_id)
            db.add(job)
        job.title = row["title"][:300]
        job.description = plain_text(row.get("content") or "")
        job.location = ((row.get("location") or {}).get("name") or "")[:255] or None
        job.original_job_url = job.application_url = row["absolute_url"]
        job.dedup_hash = hashlib.sha256(external_id.encode()).hexdigest()
        # updated_at is not the original posting date.
        published = row.get("first_published")
        try:
            job.posted_at = datetime.fromisoformat(published.replace("Z", "+00:00")) if published else None
        except ValueError:
            job.posted_at = None
        job.last_verified_at = now
        job.is_active = True
    db.flush()
    # Only expire jobs after a successful full board response.
    for job in db.query(Job).filter_by(source_id=source.id, company_id=company.id).all():
        if job.external_job_id not in seen and job.external_job_id.startswith(token + ":"):
            job.is_active = False
    source.last_synced_at = now
    source.last_error = None
    return len(seen)
