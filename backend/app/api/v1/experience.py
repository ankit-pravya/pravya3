"""Work Experience API routes."""

from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import NotFoundException
from app.models.work_experience import WorkExperience
from app.models.user import User
from app.schemas.profile import ExperienceCreate, ExperienceUpdate, ReorderRequest
from app.schemas.user import APIResponse

router = APIRouter(prefix="/profile/me/experience", tags=["Work Experience"])


@router.get("", response_model=APIResponse)
async def list_experiences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user's work experiences."""
    result = await db.execute(
        select(WorkExperience)
        .where(WorkExperience.user_id == current_user.id)
        .order_by(WorkExperience.sort_order, WorkExperience.start_date.desc())
    )
    experiences = result.scalars().all()
    data = [
        {
            "id": str(e.id),
            "company_name": e.company_name,
            "company_logo_url": e.company_logo_url,
            "job_title": e.job_title,
            "employment_type": e.employment_type.value if e.employment_type else None,
            "location": e.location,
            "is_remote": e.is_remote,
            "start_date": e.start_date.isoformat(),
            "end_date": e.end_date.isoformat() if e.end_date else None,
            "is_current": e.is_current,
            "description": e.description,
            "responsibilities": e.responsibilities,
            "achievements": e.achievements,
            "technologies_used": [str(t) for t in (e.technologies_used or [])],
            "team_size": e.team_size,
            "is_verified": e.is_verified,
        }
        for e in experiences
    ]
    return APIResponse(success=True, data=data)


@router.post("", response_model=APIResponse)
async def add_experience(
    body: ExperienceCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a work experience entry."""
    exp = WorkExperience(
        user_id=current_user.id,
        company_name=body.company_name,
        job_title=body.job_title,
        employment_type=body.employment_type,
        location=body.location,
        is_remote=body.is_remote,
        start_date=body.start_date,
        end_date=body.end_date,
        is_current=body.is_current,
        description=body.description,
        responsibilities=body.responsibilities,
        achievements=body.achievements,
        technologies_used=body.technologies_used,
        team_size=body.team_size,
    )
    db.add(exp)
    await db.flush()
    return APIResponse(success=True, data={"id": str(exp.id), "message": "Experience added"})


@router.put("/{exp_id}", response_model=APIResponse)
async def update_experience(
    exp_id: UUID,
    body: ExperienceUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update a work experience entry."""
    result = await db.execute(
        select(WorkExperience).where(WorkExperience.id == exp_id, WorkExperience.user_id == current_user.id)
    )
    exp = result.scalar_one_or_none()
    if not exp:
        raise NotFoundException("WorkExperience")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if hasattr(exp, key):
            setattr(exp, key, value)
    return APIResponse(success=True, data={"message": "Experience updated"})


@router.delete("/{exp_id}", response_model=APIResponse)
async def delete_experience(
    exp_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Delete a work experience entry."""
    result = await db.execute(
        select(WorkExperience).where(WorkExperience.id == exp_id, WorkExperience.user_id == current_user.id)
    )
    exp = result.scalar_one_or_none()
    if not exp:
        raise NotFoundException("WorkExperience")
    await db.delete(exp)
    return APIResponse(success=True, data={"message": "Experience deleted"})


@router.put("/reorder", response_model=APIResponse)
async def reorder_experiences(
    body: ReorderRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Reorder work experiences."""
    for idx, item_id in enumerate(body.item_ids):
        result = await db.execute(
            select(WorkExperience).where(WorkExperience.id == item_id, WorkExperience.user_id == current_user.id)
        )
        exp = result.scalar_one_or_none()
        if exp:
            exp.sort_order = idx
    return APIResponse(success=True, data={"message": "Reordered"})
