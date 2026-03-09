"""Onboarding API routes — multi-step wizard, GitHub import, onboarding completion."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.models.skill import Skill, UserSkill
from app.models.work_experience import WorkExperience
from app.models.extended_profile import AvailabilitySchedule, ServiceOffering
from app.models.activity import ActivityLog, ActivityType
from app.schemas.user import APIResponse
from app.services.github_import_service import GitHubImportService

router = APIRouter(prefix="/onboarding", tags=["Onboarding"])


# ─── Schemas ──────────────────────────────────────

class OnboardingProfileUpdate(BaseModel):
    full_name: Optional[str] = Field(None, max_length=255)
    username: Optional[str] = Field(None, max_length=100)
    professional_title: Optional[str] = Field(None, max_length=255)
    current_company: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=255)
    remote_preference: Optional[str] = None
    bio: Optional[str] = Field(None, max_length=5000)
    pronouns: Optional[str] = Field(None, max_length=50)


class OnboardingSkillsUpdate(BaseModel):
    skill_slugs: list[str]
    skill_levels: Optional[dict[str, str]] = None  # slug -> "Beginner"|"Mid"|"Advanced"|"Expert"


class OnboardingExperienceAdd(BaseModel):
    company_name: str = Field(..., max_length=255)
    job_title: str = Field(..., max_length=255)
    start_date: str
    end_date: Optional[str] = None
    is_current: bool = False


class OnboardingCareerGoals(BaseModel):
    target_companies: list[str] = []
    desired_role: Optional[str] = None
    career_goal: Optional[str] = None
    salary_range: Optional[str] = None
    timeline: Optional[str] = None
    willing_to_relocate: bool = False


class OnboardingMonetization(BaseModel):
    want_to_monetize: bool = False
    services: list[str] = []  # service type IDs
    hourly_rate: Optional[float] = None
    weekly_availability: Optional[str] = None


class OnboardingPreferences(BaseModel):
    is_open_to_work: bool = False
    is_open_to_collab: bool = True
    is_hiring: bool = False
    want_mentor: bool = False
    want_mentee: bool = False
    interests: list[str] = []


class OnboardingComplete(BaseModel):
    """Sent when the entire onboarding wizard is complete."""
    profile: Optional[OnboardingProfileUpdate] = None
    skills: Optional[OnboardingSkillsUpdate] = None
    experiences: Optional[list[OnboardingExperienceAdd]] = None
    career: Optional[OnboardingCareerGoals] = None
    monetization: Optional[OnboardingMonetization] = None
    preferences: Optional[OnboardingPreferences] = None


# ─── Routes ───────────────────────────────────────

@router.post("/import-github", response_model=APIResponse)
async def trigger_github_import(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Trigger GitHub data import for the current user."""
    service = GitHubImportService(db)
    result = await service.import_full_profile(current_user.id)
    return APIResponse(success=True, data=result)


@router.put("/step/profile", response_model=APIResponse)
async def update_onboarding_profile(
    body: OnboardingProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save onboarding step 1: basic profile info."""
    for key, value in body.model_dump(exclude_unset=True).items():
        if hasattr(current_user, key) and value is not None:
            setattr(current_user, key, value)
    return APIResponse(success=True, data={"message": "Profile updated"})


@router.put("/step/skills", response_model=APIResponse)
async def update_onboarding_skills(
    body: OnboardingSkillsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save onboarding step 2: skills selection."""
    added = 0
    for slug in body.skill_slugs:
        skill_result = await db.execute(select(Skill).where(Skill.slug == slug))
        skill = skill_result.scalar_one_or_none()
        if not skill:
            continue
        existing = await db.execute(
            select(UserSkill).where(UserSkill.user_id == current_user.id, UserSkill.skill_id == skill.id)
        )
        if not existing.scalar_one_or_none():
            db.add(UserSkill(user_id=current_user.id, skill_id=skill.id))
            added += 1
    return APIResponse(success=True, data={"skills_added": added, "total": len(body.skill_slugs)})


@router.put("/step/experience", response_model=APIResponse)
async def update_onboarding_experience(
    body: list[OnboardingExperienceAdd],
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save onboarding step 3: work experience entries."""
    from datetime import date as date_type
    added = 0
    for exp in body:
        try:
            start = date_type.fromisoformat(exp.start_date) if exp.start_date else None
        except ValueError:
            start = None
        try:
            end = date_type.fromisoformat(exp.end_date) if exp.end_date else None
        except ValueError:
            end = None

        if start:
            we = WorkExperience(
                user_id=current_user.id,
                company_name=exp.company_name,
                job_title=exp.job_title,
                start_date=start,
                end_date=end,
                is_current=exp.is_current,
            )
            db.add(we)
            added += 1
    return APIResponse(success=True, data={"experiences_added": added})


@router.put("/step/career", response_model=APIResponse)
async def update_onboarding_career(
    body: OnboardingCareerGoals,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save onboarding step 4: career goals (stored as user metadata)."""
    # Store career goals in activity log as metadata for Career Intelligence module
    activity = ActivityLog(
        user_id=current_user.id,
        activity_type=ActivityType.PROFILE_UPDATED,
        title="Career goals set during onboarding",
        metadata_json={
            "target_companies": body.target_companies,
            "desired_role": body.desired_role,
            "career_goal": body.career_goal,
            "salary_range": body.salary_range,
            "timeline": body.timeline,
            "willing_to_relocate": body.willing_to_relocate,
        },
    )
    db.add(activity)
    return APIResponse(success=True, data={"message": "Career goals saved"})


@router.put("/step/monetization", response_model=APIResponse)
async def update_onboarding_monetization(
    body: OnboardingMonetization,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save onboarding step 5: monetization preferences."""
    if body.want_to_monetize:
        SERVICE_NAMES = {
            "interview": "Mock Interviews", "review": "Code Reviews",
            "consult": "Technical Consulting", "mentor": "1-on-1 Mentoring",
            "teach": "Workshops & Teaching", "freelance": "Freelance Development",
        }
        for svc_id in body.services:
            svc_name = SERVICE_NAMES.get(svc_id, svc_id)
            db.add(ServiceOffering(
                user_id=current_user.id,
                service_name=svc_name,
                rate_amount=body.hourly_rate,
                rate_type="hourly",
                is_available=True,
            ))
        if body.weekly_availability:
            existing = await db.execute(select(AvailabilitySchedule).where(AvailabilitySchedule.user_id == current_user.id))
            avail = existing.scalar_one_or_none()
            if not avail:
                avail = AvailabilitySchedule(user_id=current_user.id)
                db.add(avail)
            avail.max_hours_per_week = int(body.weekly_availability.split("-")[0]) if "-" in (body.weekly_availability or "") else 10
            avail.is_accepting_clients = True

    return APIResponse(success=True, data={"message": "Monetization saved"})


@router.put("/step/preferences", response_model=APIResponse)
async def update_onboarding_preferences(
    body: OnboardingPreferences,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save onboarding step 6: visibility and preferences."""
    current_user.is_open_to_work = body.is_open_to_work
    current_user.is_open_to_collab = body.is_open_to_collab
    current_user.is_hiring = body.is_hiring
    return APIResponse(success=True, data={"message": "Preferences saved"})


@router.post("/complete", response_model=APIResponse)
async def complete_onboarding(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Mark onboarding as complete. Recalculates profile completeness."""
    # Recalculate completeness
    from app.services.profile_service import ProfileService
    ps = ProfileService(db)
    current_user.profile_completeness = await ps._calculate_completeness(current_user)

    # Log activity
    db.add(ActivityLog(
        user_id=current_user.id,
        activity_type=ActivityType.PROFILE_UPDATED,
        title="Completed onboarding",
        description="Account setup wizard completed",
    ))

    return APIResponse(
        success=True,
        data={
            "message": "Onboarding complete! Welcome to Pravya.",
            "profile_completeness": current_user.profile_completeness,
            "username": current_user.username,
        },
    )
