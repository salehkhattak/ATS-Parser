import uuid
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_v1_router
from app.core.config import get_settings
from app.core.database import init_database
from app.core.rate_limit import enforce_general_rate_limit
from app.services.ai.provider import ai_gateway

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
    init_database()
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title=settings.app_name,
        version="1.0.0",
        description=(
            "Production-oriented AI-Powered ATS Resume Analyzer, Job Intelligence, "
            "Hybrid Matching, and Career Application Tracking API."
        ),
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
    )

    @application.middleware("http")
    async def security_headers_middleware(request: Request, call_next) -> Response:  # type: ignore[no-untyped-def]
        request_id = request.headers.get("X-Request-ID") or f"req_{uuid.uuid4().hex[:12]}"
        response: Response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

    @application.get(f"{settings.api_v1_prefix}/health", tags=["Health"])
    def healthcheck() -> dict[str, str]:
        return {
            "status": "healthy",
            "service": settings.app_name,
            "environment": settings.app_env,
            "active_ai_provider": ai_gateway.active_provider(),
            "storage_backend": settings.storage_backend,
        }

    application.include_router(
        api_v1_router,
        prefix=settings.api_v1_prefix,
        dependencies=[Depends(enforce_general_rate_limit)],
    )
    return application


app = create_app()
