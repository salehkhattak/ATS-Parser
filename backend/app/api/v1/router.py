from fastapi import APIRouter

from app.api.v1.applications import router as applications_router
from app.api.v1.auth import router as auth_router
from app.api.v1.jobs import router as jobs_router
from app.api.v1.matches import matches_router, recommendations_router
from app.api.v1.profile import router as profile_router
from app.api.v1.resumes import router as resumes_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(profile_router)
api_v1_router.include_router(resumes_router)
api_v1_router.include_router(jobs_router)
api_v1_router.include_router(matches_router)
api_v1_router.include_router(recommendations_router)
api_v1_router.include_router(applications_router)
