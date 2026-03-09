"""Profile service - business logic for profile operations."""

from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import NotFoundException, ForbiddenException
from app.models.user import User
from app.models.skill import UserSkill
from app.models.work_experience import WorkExperience
from app.models.education import Education
from app.models.certification import Certification
from app.models.portfolio import PortfolioProject
from app.models.assessment import AssessmentAttempt
from app.models.activity import ActivityLog, ActivityType, ProfilePrivacySettings
from app.utils.cache import cache_get, cache_set, cache_delete


class ProfileService:
    """Profile business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_profile(self, user_id: UUID) -> User:
        """Get full profile for the authenticated user."""
        result = await self.db.execute(
            select(User)
            .where(User.id == user_id)
            .options(
                selectinload(User.skills),
                selectinload(User.work_experiences),
                selectinload(User.education_entries),
                selectinload(User.certifications),
                selectinload(User.portfolio_projects),
                selectinload(User.privacy_settings),
            )
        )
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundException("User")
        return user

    async def get_public_profile(self, username: str, viewer: Optional[User] = None) -> dict:
        """Get privacy-filtered public profile."""
        result = await self.db.execute(
            select(User)
            .where(User.username == username)
            .options(
                selectinload(User.skills),
                selectinload(User.work_experiences),
                selectinload(User.education_entries),
                selectinload(User.certifications),
                selectinload(User.portfolio_projects),
                selectinload(User.privacy_settings),
            )
        )
        user = result.scalar_one_or_none()
        if not user:
            raise NotFoundException("User")

        privacy = user.privacy_settings
        is_owner = viewer and viewer.id == user.id

        # Build privacy-filtered response
        profile_data: dict[str, Any] = {
            "id": str(user.id),
            "full_name": user.full_name,
            "username": user.username,
            "professional_title": user.professional_title,
            "current_company": user.current_company,
            "location": user.location,
            "remote_preference": user.remote_preference.value if user.remote_preference else None,
            "bio": user.bio,
            "pronouns": user.pronouns,
            "profile_photo_url": user.profile_photo_url,
            "banner_image_url": user.banner_image_url,
            "website_url": user.website_url,
            "linkedin_url": user.linkedin_url,
            "github_url": user.github_url,
            "twitter_url": user.twitter_url,
            "is_verified": user.is_verified,
            "is_open_to_work": user.is_open_to_work,
            "is_hiring": user.is_hiring,
            "is_open_to_collab": user.is_open_to_collab,
            "profile_completeness": user.profile_completeness,
            "created_at": user.created_at.isoformat() if user.created_at else None,
        }

        # Privacy-gated fields
        if is_owner or (privacy and privacy.email_visibility.value == "public"):
            profile_data["email"] = user.email
        if is_owner or (privacy and privacy.phone_visibility.value == "public"):
            profile_data["phone"] = user.phone

        # Skills (privacy-filtered)
        skills_data = []
        for us in user.skills:
            if is_owner or us.visibility.value == "public":
                skills_data.append({
                    "id": str(us.id),
                    "skill_id": str(us.skill_id),
                    "score": float(us.score),
                    "level": us.level.value,
                    "percentile_rank": us.percentile_rank,
                    "trend": us.trend.value,
                    "peer_endorsement_count": us.peer_endorsement_count,
                    "is_verified": us.is_verified,
                    "last_assessed_at": us.last_assessed_at.isoformat() if us.last_assessed_at else None,
                })
        profile_data["skills"] = skills_data

        # Work experiences
        experiences = sorted(user.work_experiences, key=lambda x: x.sort_order)
        profile_data["work_experiences"] = [
            {
                "id": str(e.id),
                "company_name": e.company_name,
                "company_logo_url": e.company_logo_url,
                "job_title": e.job_title,
                "employment_type": e.employment_type.value if e.employment_type else None,
                "location": e.location,
                "is_remote": e.is_remote,
                "start_date": e.start_date.isoformat() if e.start_date else None,
                "end_date": e.end_date.isoformat() if e.end_date else None,
                "is_current": e.is_current,
                "description": e.description,
                "achievements": e.achievements,
                "is_verified": e.is_verified,
            }
            for e in experiences
        ]

        # Education
        profile_data["education"] = [
            {
                "id": str(ed.id),
                "institution_name": ed.institution_name,
                "degree": ed.degree,
                "field_of_study": ed.field_of_study,
                "start_date": ed.start_date.isoformat() if ed.start_date else None,
                "end_date": ed.end_date.isoformat() if ed.end_date else None,
                "is_current": ed.is_current,
            }
            for ed in user.education_entries
        ]

        # Certifications
        profile_data["certifications"] = [
            {
                "id": str(c.id),
                "name": c.name,
                "issuing_organization": c.issuing_organization,
                "issue_date": c.issue_date.isoformat() if c.issue_date else None,
                "credential_url": c.credential_url,
                "is_verified": c.is_verified,
            }
            for c in user.certifications
        ]

        # Portfolio
        profile_data["portfolio"] = [
            {
                "id": str(p.id),
                "title": p.title,
                "description": p.description,
                "project_type": p.project_type.value if p.project_type else None,
                "live_url": p.live_url,
                "github_url": p.github_url,
                "is_featured": p.is_featured,
            }
            for p in sorted(user.portfolio_projects, key=lambda x: x.sort_order)
        ]

        return profile_data

    async def update_profile(self, user: User, data: dict) -> User:
        """Update profile fields."""
        allowed_fields = {
            "full_name", "professional_title", "current_company", "location",
            "remote_preference", "bio", "pronouns", "phone", "website_url",
            "linkedin_url", "github_url", "twitter_url", "is_open_to_work",
            "is_hiring", "is_open_to_collab",
        }
        for key, value in data.items():
            if key in allowed_fields and value is not None:
                setattr(user, key, value)

        # Recalculate completeness
        user.profile_completeness = await self._calculate_completeness(user)

        # Log activity
        activity = ActivityLog(
            user_id=user.id,
            activity_type=ActivityType.PROFILE_UPDATED,
            title="Profile Updated",
            description="Updated profile information",
        )
        self.db.add(activity)

        # Invalidate cache
        await cache_delete(f"profile:{user.id}")
        await cache_delete(f"profile:public:{user.username}")

        return user

    async def _calculate_completeness(self, user: User) -> int:
        """Calculate profile completeness percentage."""
        score = 0
        checks = [
            (user.full_name, 10),
            (user.professional_title, 10),
            (user.bio, 10),
            (user.profile_photo_url, 10),
            (user.location, 5),
            (user.current_company, 5),
            (user.linkedin_url or user.github_url, 5),
            (user.website_url, 5),
        ]
        for value, weight in checks:
            if value:
                score += weight

        # Check skills
        skill_count = await self.db.execute(
            select(func.count(UserSkill.id)).where(UserSkill.user_id == user.id)
        )
        if (skill_count.scalar() or 0) >= 3:
            score += 15

        # Check experience
        exp_count = await self.db.execute(
            select(func.count(WorkExperience.id)).where(WorkExperience.user_id == user.id)
        )
        if (exp_count.scalar() or 0) >= 1:
            score += 10

        # Check education
        edu_count = await self.db.execute(
            select(func.count(Education.id)).where(Education.user_id == user.id)
        )
        if (edu_count.scalar() or 0) >= 1:
            score += 10

        # Check portfolio
        port_count = await self.db.execute(
            select(func.count(PortfolioProject.id)).where(PortfolioProject.user_id == user.id)
        )
        if (port_count.scalar() or 0) >= 1:
            score += 5

        return min(score, 100)

    async def get_completeness_breakdown(self, user: User) -> dict:
        """Get detailed completeness breakdown."""
        breakdown = {
            "basic_info": {"completed": bool(user.full_name and user.professional_title), "weight": 20},
            "bio": {"completed": bool(user.bio), "weight": 10},
            "photo": {"completed": bool(user.profile_photo_url), "weight": 10},
            "location": {"completed": bool(user.location), "weight": 5},
            "social_links": {"completed": bool(user.linkedin_url or user.github_url), "weight": 5},
        }
        
        skill_count = await self.db.execute(
            select(func.count(UserSkill.id)).where(UserSkill.user_id == user.id)
        )
        breakdown["skills"] = {"completed": (skill_count.scalar() or 0) >= 3, "weight": 15, "count": skill_count.scalar() or 0}
        
        exp_count = await self.db.execute(
            select(func.count(WorkExperience.id)).where(WorkExperience.user_id == user.id)
        )
        breakdown["experience"] = {"completed": (exp_count.scalar() or 0) >= 1, "weight": 10}
        
        edu_count = await self.db.execute(
            select(func.count(Education.id)).where(Education.user_id == user.id)
        )
        breakdown["education"] = {"completed": (edu_count.scalar() or 0) >= 1, "weight": 10}

        total = sum(v["weight"] for v in breakdown.values() if v["completed"])
        return {"total_percentage": min(total, 100), "breakdown": breakdown}
