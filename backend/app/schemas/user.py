"""Pydantic schemas for user/profile endpoints."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator


# ─── Auth Schemas ─────────────────────────────────────────
class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=255)
    username: str = Field(..., min_length=3, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        if not any(c in "!@#$%^&*()_+-=[]{}|;:',.<>?" for c in v):
            raise ValueError("Password must contain at least one special character")
        return v


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshRequest(BaseModel):
    refresh_token: str


# ─── Profile Schemas ─────────────────────────────────────
class ProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    professional_title: Optional[str] = Field(None, max_length=255)
    current_company: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    remote_preference: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=5000)
    pronouns: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=50)
    website_url: Optional[str] = Field(None, max_length=500)
    linkedin_url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    twitter_url: Optional[str] = Field(None, max_length=500)
    is_open_to_work: Optional[bool] = None
    is_hiring: Optional[bool] = None
    is_open_to_collab: Optional[bool] = None


class ProfileResponse(BaseModel):
    id: UUID
    email: Optional[str] = None  # Privacy-gated
    full_name: str
    username: str
    professional_title: Optional[str] = None
    current_company: Optional[str] = None
    location: Optional[str] = None
    remote_preference: Optional[str] = None
    bio: Optional[str] = None
    pronouns: Optional[str] = None
    profile_photo_url: Optional[str] = None
    banner_image_url: Optional[str] = None
    phone: Optional[str] = None  # Privacy-gated
    website_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    github_url: Optional[str] = None
    twitter_url: Optional[str] = None
    is_verified: bool = False
    is_open_to_work: bool = False
    is_hiring: bool = False
    is_open_to_collab: bool = False
    profile_completeness: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class ProfileCompletenessResponse(BaseModel):
    total_percentage: int
    breakdown: dict[str, dict]


# ─── API Envelope ─────────────────────────────────────────
class PaginationMeta(BaseModel):
    page: int = 1
    per_page: int = 20
    total: int = 0
    total_pages: int = 0


class APIResponse(BaseModel):
    success: bool = True
    data: Optional[dict | list] = None
    meta: Optional[PaginationMeta] = None
    errors: Optional[list[dict]] = None


class APIError(BaseModel):
    field: Optional[str] = None
    message: str
    code: str
