"""Pydantic schemas for all profile sub-modules."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ─── Skill Schemas ───────────────────────────────────────
class SkillResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    category: str
    icon_url: Optional[str] = None
    description: Optional[str] = None
    model_config = {"from_attributes": True}


class UserSkillCreate(BaseModel):
    skill_id: UUID
    visibility: str = "public"


class UserSkillResponse(BaseModel):
    id: UUID
    skill_id: UUID
    skill_name: Optional[str] = None
    skill_category: Optional[str] = None
    score: Decimal
    level: str
    percentile_rank: Optional[int] = None
    trend: str
    last_assessed_at: Optional[datetime] = None
    next_reassessment_due: Optional[datetime] = None
    verification_hash: Optional[str] = None
    peer_endorsement_count: int = 0
    is_verified: bool = False
    visibility: str = "public"
    score_components: Optional[list[dict]] = None
    model_config = {"from_attributes": True}


class SkillHistoryResponse(BaseModel):
    assessments: list[dict]
    trend_data: list[dict]


# ─── Work Experience Schemas ─────────────────────────────
class ExperienceCreate(BaseModel):
    company_name: str = Field(..., max_length=255)
    job_title: str = Field(..., max_length=255)
    employment_type: Optional[str] = None
    location: Optional[str] = Field(None, max_length=255)
    is_remote: bool = False
    start_date: date
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None
    responsibilities: Optional[list[str]] = None
    achievements: Optional[list[dict]] = None
    technologies_used: Optional[list[UUID]] = None
    team_size: Optional[int] = None


class ExperienceUpdate(ExperienceCreate):
    company_name: Optional[str] = Field(None, max_length=255)
    job_title: Optional[str] = Field(None, max_length=255)
    start_date: Optional[date] = None


class ExperienceResponse(BaseModel):
    id: UUID
    company_name: str
    company_logo_url: Optional[str] = None
    job_title: str
    employment_type: Optional[str] = None
    location: Optional[str] = None
    is_remote: bool = False
    start_date: date
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None
    responsibilities: Optional[list] = None
    achievements: Optional[list] = None
    technologies_used: Optional[list] = None
    team_size: Optional[int] = None
    is_verified: bool = False
    model_config = {"from_attributes": True}


class ReorderRequest(BaseModel):
    item_ids: list[UUID]


# ─── Education Schemas ───────────────────────────────────
class EducationCreate(BaseModel):
    institution_name: str = Field(..., max_length=255)
    degree: Optional[str] = Field(None, max_length=255)
    field_of_study: Optional[str] = Field(None, max_length=255)
    gpa: Optional[float] = Field(None, ge=0, le=10)
    show_gpa: bool = False
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None


class EducationUpdate(EducationCreate):
    institution_name: Optional[str] = Field(None, max_length=255)


class EducationResponse(BaseModel):
    id: UUID
    institution_name: str
    institution_logo_url: Optional[str] = None
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    gpa: Optional[float] = None
    show_gpa: bool = False
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_current: bool = False
    description: Optional[str] = None
    model_config = {"from_attributes": True}


# ─── Certification Schemas ───────────────────────────────
class CertificationCreate(BaseModel):
    name: str = Field(..., max_length=255)
    issuing_organization: Optional[str] = Field(None, max_length=255)
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = Field(None, max_length=255)
    credential_url: Optional[str] = Field(None, max_length=500)


class CertificationUpdate(CertificationCreate):
    name: Optional[str] = Field(None, max_length=255)


class CertificationResponse(BaseModel):
    id: UUID
    name: str
    issuing_organization: Optional[str] = None
    issue_date: Optional[date] = None
    expiry_date: Optional[date] = None
    credential_id: Optional[str] = None
    credential_url: Optional[str] = None
    is_verified: bool = False
    model_config = {"from_attributes": True}


# ─── Portfolio Schemas ───────────────────────────────────
class PortfolioCreate(BaseModel):
    title: str = Field(..., max_length=255)
    description: Optional[str] = None
    project_type: Optional[str] = None
    technologies: Optional[list[UUID]] = None
    live_url: Optional[str] = Field(None, max_length=500)
    github_url: Optional[str] = Field(None, max_length=500)
    impact_metrics: Optional[list[dict]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_featured: bool = False


class PortfolioUpdate(PortfolioCreate):
    title: Optional[str] = Field(None, max_length=255)


class PortfolioResponse(BaseModel):
    id: UUID
    title: str
    description: Optional[str] = None
    project_type: Optional[str] = None
    technologies: Optional[list] = None
    live_url: Optional[str] = None
    github_url: Optional[str] = None
    architecture_diagram_url: Optional[str] = None
    screenshots: Optional[list] = None
    impact_metrics: Optional[list] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_featured: bool = False
    model_config = {"from_attributes": True}


# ─── Assessment Schemas ──────────────────────────────────
class AssessmentAttemptResponse(BaseModel):
    id: UUID
    skill_id: UUID
    skill_name: Optional[str] = None
    assessment_type: str
    score: Decimal
    max_score: Decimal
    percentage: Decimal
    duration_seconds: Optional[int] = None
    passed: bool = False
    badge_earned: Optional[str] = None
    percentile: Optional[int] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    model_config = {"from_attributes": True}


# ─── Endorsement Schemas ─────────────────────────────────
class EndorsementCreate(BaseModel):
    endorsed_user_id: UUID
    skill_id: UUID
    message: Optional[str] = Field(None, max_length=1000)


class EndorsementResponse(BaseModel):
    id: UUID
    endorser_id: UUID
    endorser_name: Optional[str] = None
    endorsed_user_id: UUID
    skill_id: UUID
    skill_name: Optional[str] = None
    message: Optional[str] = None
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── Privacy Schemas ─────────────────────────────────────
class PrivacySettingsUpdate(BaseModel):
    show_skill_scores: Optional[bool] = None
    share_learning_progress: Optional[bool] = None
    anonymous_peer_reviews: Optional[bool] = None
    profile_visibility: Optional[str] = None
    email_visibility: Optional[str] = None
    phone_visibility: Optional[str] = None
    assessment_visibility: Optional[str] = None
    earnings_visibility: Optional[str] = None
    notification_email_frequency: Optional[str] = None
    enable_retake_reminders: Optional[bool] = None
    reminder_timing: Optional[str] = None
    daily_practice_challenges: Optional[bool] = None
    skill_gap_analysis_reports: Optional[bool] = None
    learning_path_updates: Optional[bool] = None
    practice_difficulty: Optional[str] = None


class PrivacySettingsResponse(BaseModel):
    show_skill_scores: bool = True
    share_learning_progress: bool = False
    anonymous_peer_reviews: bool = True
    profile_visibility: str = "public"
    email_visibility: str = "connections"
    phone_visibility: str = "private"
    assessment_visibility: str = "public"
    earnings_visibility: str = "private"
    notification_email_frequency: str = "daily"
    enable_retake_reminders: bool = True
    reminder_timing: str = "1_month"
    daily_practice_challenges: bool = True
    skill_gap_analysis_reports: bool = True
    learning_path_updates: bool = False
    practice_difficulty: str = "adaptive"
    model_config = {"from_attributes": True}


# ─── Activity Schemas ────────────────────────────────────
class ActivityResponse(BaseModel):
    id: UUID
    activity_type: str
    title: str
    description: Optional[str] = None
    metadata_json: Optional[dict] = None
    created_at: datetime
    model_config = {"from_attributes": True}


# ─── Peer Review Schemas ─────────────────────────────────
class PeerReviewSubmit(BaseModel):
    code_quality_score: Decimal = Field(..., ge=0, le=10)
    performance_score: Decimal = Field(..., ge=0, le=10)
    understanding_score: Decimal = Field(..., ge=0, le=10)
    edge_cases_score: Decimal = Field(..., ge=0, le=10)
    feedback: Optional[str] = Field(None, max_length=5000)


class PeerReviewResponse(BaseModel):
    id: UUID
    reviewer_id: Optional[UUID] = None
    assessment_attempt_id: UUID
    code_quality_score: Optional[Decimal] = None
    performance_score: Optional[Decimal] = None
    understanding_score: Optional[Decimal] = None
    edge_cases_score: Optional[Decimal] = None
    overall_score: Optional[Decimal] = None
    feedback: Optional[str] = None
    status: str
    submitted_at: Optional[datetime] = None
    model_config = {"from_attributes": True}
