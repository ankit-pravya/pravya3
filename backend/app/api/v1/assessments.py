"""Assessments, Endorsements, Reviews, Activity, Privacy API routes."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_optional_user
from app.exceptions import NotFoundException
from app.models.assessment import AssessmentAttempt
from app.models.endorsement import Endorsement, PeerReview, ReviewStatus
from app.models.activity import ActivityLog, ProfilePrivacySettings
from app.models.skill import Skill, UserSkill
from app.models.user import User
from app.schemas.profile import (
    EndorsementCreate, PeerReviewSubmit, PrivacySettingsUpdate,
)
from app.schemas.user import APIResponse, PaginationMeta
from app.utils.pagination import paginate

assessments_router = APIRouter(tags=["Assessments"])
endorsements_router = APIRouter(prefix="/endorsements", tags=["Endorsements"])
reviews_router = APIRouter(prefix="/reviews", tags=["Peer Reviews"])
activity_router = APIRouter(tags=["Activity"])
privacy_router = APIRouter(prefix="/profile/me/privacy", tags=["Privacy"])


# ─── Assessments ──────────────────────────────────────────
@assessments_router.get("/profile/me/assessments", response_model=APIResponse)
async def my_assessment_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user's assessment history."""
    query = (
        select(AssessmentAttempt)
        .where(AssessmentAttempt.user_id == current_user.id)
        .order_by(AssessmentAttempt.created_at.desc())
    )
    result = await paginate(db, query, page, per_page)

    # Fetch skill names
    skill_ids = [a.skill_id for a in result.items]
    skills_result = await db.execute(select(Skill).where(Skill.id.in_(skill_ids)))
    skills_map = {s.id: s.name for s in skills_result.scalars().all()}

    data = [
        {
            "id": str(a.id),
            "skill_id": str(a.skill_id),
            "skill_name": skills_map.get(a.skill_id),
            "assessment_type": a.assessment_type.value,
            "score": float(a.score),
            "max_score": float(a.max_score),
            "percentage": float(a.percentage),
            "duration_seconds": a.duration_seconds,
            "passed": a.passed,
            "badge_earned": a.badge_earned,
            "percentile": a.percentile,
            "completed_at": a.completed_at.isoformat() if a.completed_at else None,
        }
        for a in result.items
    ]
    return APIResponse(
        success=True,
        data=data,
        meta=PaginationMeta(page=result.page, per_page=result.per_page, total=result.total, total_pages=result.total_pages),
    )


# ─── Endorsements ─────────────────────────────────────────
@endorsements_router.post("", response_model=APIResponse)
async def give_endorsement(
    body: EndorsementCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Endorse a user's skill."""
    if current_user.id == body.endorsed_user_id:
        return APIResponse(success=False, errors=[{"message": "Cannot endorse yourself", "code": "SELF_ENDORSE"}])

    # Check duplicate
    existing = await db.execute(
        select(Endorsement).where(
            Endorsement.endorser_id == current_user.id,
            Endorsement.endorsed_user_id == body.endorsed_user_id,
            Endorsement.skill_id == body.skill_id,
        )
    )
    if existing.scalar_one_or_none():
        return APIResponse(success=False, errors=[{"message": "Already endorsed", "code": "DUPLICATE"}])

    endorsement = Endorsement(
        endorser_id=current_user.id,
        endorsed_user_id=body.endorsed_user_id,
        skill_id=body.skill_id,
        message=body.message,
    )
    db.add(endorsement)

    # Increment count on user_skill
    us_result = await db.execute(
        select(UserSkill).where(UserSkill.user_id == body.endorsed_user_id, UserSkill.skill_id == body.skill_id)
    )
    user_skill = us_result.scalar_one_or_none()
    if user_skill:
        user_skill.peer_endorsement_count += 1

    await db.flush()
    return APIResponse(success=True, data={"id": str(endorsement.id), "message": "Endorsement given"})


@endorsements_router.delete("/{endorsement_id}", response_model=APIResponse)
async def remove_endorsement(
    endorsement_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove an endorsement."""
    result = await db.execute(
        select(Endorsement).where(Endorsement.id == endorsement_id, Endorsement.endorser_id == current_user.id)
    )
    endorsement = result.scalar_one_or_none()
    if not endorsement:
        raise NotFoundException("Endorsement")
    await db.delete(endorsement)
    return APIResponse(success=True, data={"message": "Endorsement removed"})


@endorsements_router.get("/profile/{username}/endorsements", response_model=APIResponse)
async def get_endorsements(username: str, db: AsyncSession = Depends(get_db)):
    """Get endorsements for a user."""
    user_result = await db.execute(select(User).where(User.username == username))
    user = user_result.scalar_one_or_none()
    if not user:
        raise NotFoundException("User")

    result = await db.execute(
        select(Endorsement)
        .where(Endorsement.endorsed_user_id == user.id)
        .order_by(Endorsement.created_at.desc())
    )
    endorsements = result.scalars().all()

    data = [
        {
            "id": str(e.id),
            "endorser_id": str(e.endorser_id),
            "skill_id": str(e.skill_id),
            "message": e.message,
            "created_at": e.created_at.isoformat(),
        }
        for e in endorsements
    ]
    return APIResponse(success=True, data=data)


# ─── Peer Reviews ─────────────────────────────────────────
@reviews_router.get("/queue", response_model=APIResponse)
async def review_queue(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get pending review assignments."""
    result = await db.execute(
        select(PeerReview)
        .where(PeerReview.reviewer_id == current_user.id, PeerReview.status == ReviewStatus.PENDING)
        .order_by(PeerReview.created_at.asc())
    )
    reviews = result.scalars().all()
    data = [
        {
            "id": str(r.id),
            "assessment_attempt_id": str(r.assessment_attempt_id),
            "status": r.status.value,
            "created_at": r.created_at.isoformat(),
        }
        for r in reviews
    ]
    return APIResponse(success=True, data=data)


@reviews_router.post("/{review_id}/submit", response_model=APIResponse)
async def submit_review(
    review_id: UUID,
    body: PeerReviewSubmit,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Submit a peer review."""
    result = await db.execute(
        select(PeerReview).where(PeerReview.id == review_id, PeerReview.reviewer_id == current_user.id)
    )
    review = result.scalar_one_or_none()
    if not review:
        raise NotFoundException("PeerReview")

    review.code_quality_score = body.code_quality_score
    review.performance_score = body.performance_score
    review.understanding_score = body.understanding_score
    review.edge_cases_score = body.edge_cases_score
    review.overall_score = (
        body.code_quality_score + body.performance_score + body.understanding_score + body.edge_cases_score
    ) / 4
    review.feedback = body.feedback
    review.status = ReviewStatus.SUBMITTED
    review.submitted_at = datetime.now(timezone.utc)

    return APIResponse(success=True, data={"message": "Review submitted"})


@reviews_router.get("/stats", response_model=APIResponse)
async def review_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get reviewer statistics."""
    total = await db.execute(
        select(func.count(PeerReview.id)).where(
            PeerReview.reviewer_id == current_user.id,
            PeerReview.status == ReviewStatus.SUBMITTED,
        )
    )
    avg_score = await db.execute(
        select(func.avg(PeerReview.overall_score)).where(
            PeerReview.reviewer_id == current_user.id,
            PeerReview.status == ReviewStatus.SUBMITTED,
        )
    )
    return APIResponse(
        success=True,
        data={
            "total_reviews": total.scalar() or 0,
            "average_score": float(avg_score.scalar() or 0),
        },
    )


# ─── Activity ────────────────────────────────────────────
@activity_router.get("/profile/{username}/activity", response_model=APIResponse)
async def get_activity(
    username: str,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get user's activity feed."""
    user_result = await db.execute(select(User).where(User.username == username))
    user = user_result.scalar_one_or_none()
    if not user:
        raise NotFoundException("User")

    query = (
        select(ActivityLog)
        .where(ActivityLog.user_id == user.id)
        .order_by(ActivityLog.created_at.desc())
    )
    result = await paginate(db, query, page, per_page)
    data = [
        {
            "id": str(a.id),
            "activity_type": a.activity_type.value,
            "title": a.title,
            "description": a.description,
            "metadata": a.metadata_json,
            "created_at": a.created_at.isoformat(),
        }
        for a in result.items
    ]
    return APIResponse(
        success=True,
        data=data,
        meta=PaginationMeta(page=result.page, per_page=result.per_page, total=result.total, total_pages=result.total_pages),
    )


@activity_router.get("/profile/me/contributions", response_model=APIResponse)
async def get_contributions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get contribution heatmap data (last 365 days)."""
    result = await db.execute(
        select(
            func.date(ActivityLog.created_at).label("date"),
            func.count(ActivityLog.id).label("count"),
        )
        .where(ActivityLog.user_id == current_user.id)
        .group_by(func.date(ActivityLog.created_at))
        .order_by(func.date(ActivityLog.created_at))
    )
    data = [{"date": str(row.date), "count": row.count} for row in result.all()]
    return APIResponse(success=True, data=data)


# ─── Privacy Settings ────────────────────────────────────
@privacy_router.get("", response_model=APIResponse)
async def get_privacy(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get privacy settings."""
    result = await db.execute(
        select(ProfilePrivacySettings).where(ProfilePrivacySettings.user_id == current_user.id)
    )
    settings = result.scalar_one_or_none()
    if not settings:
        settings = ProfilePrivacySettings(user_id=current_user.id)
        db.add(settings)
        await db.flush()

    return APIResponse(
        success=True,
        data={
            "show_skill_scores": settings.show_skill_scores,
            "share_learning_progress": settings.share_learning_progress,
            "anonymous_peer_reviews": settings.anonymous_peer_reviews,
            "profile_visibility": settings.profile_visibility.value,
            "email_visibility": settings.email_visibility.value,
            "phone_visibility": settings.phone_visibility.value,
            "assessment_visibility": settings.assessment_visibility.value,
            "earnings_visibility": settings.earnings_visibility,
            "notification_email_frequency": settings.notification_email_frequency.value,
            "enable_retake_reminders": settings.enable_retake_reminders,
            "reminder_timing": settings.reminder_timing.value,
            "daily_practice_challenges": settings.daily_practice_challenges,
            "skill_gap_analysis_reports": settings.skill_gap_analysis_reports,
            "learning_path_updates": settings.learning_path_updates,
            "practice_difficulty": settings.practice_difficulty.value,
        },
    )


@privacy_router.put("", response_model=APIResponse)
async def update_privacy(
    body: PrivacySettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update privacy settings."""
    result = await db.execute(
        select(ProfilePrivacySettings).where(ProfilePrivacySettings.user_id == current_user.id)
    )
    settings = result.scalar_one_or_none()
    if not settings:
        settings = ProfilePrivacySettings(user_id=current_user.id)
        db.add(settings)

    for key, value in body.model_dump(exclude_unset=True).items():
        if hasattr(settings, key) and value is not None:
            setattr(settings, key, value)

    return APIResponse(success=True, data={"message": "Privacy settings updated"})


@privacy_router.post("/data-export", response_model=APIResponse)
async def request_data_export(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Request GDPR data export."""
    # In production: queue a Celery task to generate export
    return APIResponse(
        success=True,
        data={"message": "Data export requested. You will receive an email when it's ready."},
    )
