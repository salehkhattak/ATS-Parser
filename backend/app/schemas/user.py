from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class UserProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    headline: str | None = None
    location: str | None = None
    phone: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None
    target_roles: list[str] = Field(default_factory=list)
    target_locations: list[str] = Field(default_factory=list)
    preferred_workplace: str | None = None
    years_of_experience: float | None = None
    salary_expectation_min: int | None = None
    salary_currency: str = "USD"
    updated_at: datetime


class UserMeResponse(BaseModel):
    id: str
    email: str
    full_name: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    profile: UserProfileResponse | None = None


class UserProfileUpdateRequest(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=200)
    headline: str | None = Field(default=None, max_length=255)
    location: str | None = Field(default=None, max_length=150)
    phone: str | None = Field(default=None, max_length=50)
    linkedin_url: str | None = Field(default=None, max_length=500)
    github_url: str | None = Field(default=None, max_length=500)
    portfolio_url: str | None = Field(default=None, max_length=500)
    target_roles: list[str] | None = None
    target_locations: list[str] | None = None
    preferred_workplace: Literal["remote", "hybrid", "onsite", "any"] | None = None
    years_of_experience: float | None = Field(default=None, ge=0, le=60)
    salary_expectation_min: int | None = Field(default=None, ge=0, le=5_000_000)
    salary_currency: str | None = Field(default=None, max_length=10)
