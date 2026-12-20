from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = BACKEND_ROOT.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=[str(REPO_ROOT / ".env"), str(BACKEND_ROOT / ".env")],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "TalentLens ATS & Job Intelligence"
    app_env: Literal["development", "staging", "production", "test"] = "development"
    api_v1_prefix: str = "/api/v1"

    # Security & JWT
    secret_key: str = "dev-only-secret-key-please-replace-with-64-byte-secret-in-prod"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 1440

    # CORS
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # Database (defaults to local SQLite if Postgres env is not running in standalone dev;
    # Docker Compose & production pass postgresql+psycopg://... with pgvector)
    database_url: str = f"sqlite:///{(BACKEND_ROOT / '.storage' / 'talentlens_dev.db').as_posix()}"

    # Redis & Celery
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Storage (S3 / MinIO or isolated local object store)
    storage_backend: Literal["s3", "local"] = "local"
    local_storage_path: str = str(BACKEND_ROOT / ".storage" / "objects")
    s3_endpoint_url: str | None = "http://localhost:9000"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin_secret"
    s3_bucket_name: str = "ats-resumes"
    s3_region: str = "us-east-1"

    # AI Providers
    ai_provider: Literal["auto", "openai", "gemini", "groq", "heuristic"] = "auto"
    openai_api_key: str | None = None
    openai_model: str = "gpt-4o-mini"
    openai_embedding_model: str = "text-embedding-3-small"

    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash"
    gemini_embedding_model: str = "gemini-embedding-001"

    groq_api_key: str | None = None
    groq_model: str = "llama-3.3-70b-versatile"

    # Upload & Rate Limit Policies
    max_upload_size_mb: int = 10
    rate_limit_per_minute: int = 120
    auth_rate_limit_per_minute: int = 20

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_postgres(self) -> bool:
        return self.database_url.startswith("postgresql")

    @field_validator("secret_key")
    @classmethod
    def validate_secret_key_length(cls, value: str) -> str:
        if len(value.strip()) < 16:
            raise ValueError("SECRET_KEY must be at least 16 characters long.")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
