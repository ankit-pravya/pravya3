"""Skills API routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user, get_optional_user
from app.exceptions import NotFoundException
from app.models.skill import Skill, UserSkill
from app.models.user import User
from app.schemas.profile import SkillResponse, UserSkillCreate, UserSkillResponse
from app.schemas.user import APIResponse, PaginationMeta
from app.utils.pagination import paginate

router = APIRouter(tags=["Skills"])


@router.get("/skills", response_model=APIResponse)
async def list_skills(
    category: str | None = None,
    search: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List all available skills (paginated, filterable)."""
    query = select(Skill).where(Skill.is_active == True)
    if category:
        query = query.where(Skill.category == category)
    if search:
        query = query.where(Skill.name.ilike(f"%{search}%"))
    query = query.order_by(Skill.name)

    result = await paginate(db, query, page, per_page)
    return APIResponse(
        success=True,
        data=[SkillResponse.model_validate(s).model_dump() for s in result.items],
        meta=PaginationMeta(
            page=result.page,
            per_page=result.per_page,
            total=result.total,
            total_pages=result.total_pages,
        ),
    )


@router.get("/skills/{skill_id}", response_model=APIResponse)
async def get_skill(skill_id: UUID, db: AsyncSession = Depends(get_db)):
    """Get skill details."""
    result = await db.execute(select(Skill).where(Skill.id == skill_id))
    skill = result.scalar_one_or_none()
    if not skill:
        raise NotFoundException("Skill")
    return APIResponse(success=True, data=SkillResponse.model_validate(skill).model_dump())


@router.get("/profile/me/skills", response_model=APIResponse)
async def get_my_skills(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's skills with scores."""
    result = await db.execute(
        select(UserSkill)
        .join(Skill)
        .where(UserSkill.user_id == current_user.id)
        .order_by(UserSkill.score.desc())
    )
    user_skills = result.scalars().all()
    
    # Fetch skill names
    skill_ids = [us.skill_id for us in user_skills]
    skills_result = await db.execute(select(Skill).where(Skill.id.in_(skill_ids)))
    skills_map = {s.id: s for s in skills_result.scalars().all()}
    
    data = []
    for us in user_skills:
        skill = skills_map.get(us.skill_id)
        data.append({
            "id": str(us.id),
            "skill_id": str(us.skill_id),
            "skill_name": skill.name if skill else None,
            "skill_category": skill.category.value if skill else None,
            "score": float(us.score),
            "level": us.level.value,
            "percentile_rank": us.percentile_rank,
            "trend": us.trend.value,
            "last_assessed_at": us.last_assessed_at.isoformat() if us.last_assessed_at else None,
            "next_reassessment_due": us.next_reassessment_due.isoformat() if us.next_reassessment_due else None,
            "verification_hash": us.verification_hash,
            "peer_endorsement_count": us.peer_endorsement_count,
            "is_verified": us.is_verified,
            "visibility": us.visibility.value,
        })
    
    return APIResponse(success=True, data=data)


@router.post("/profile/me/skills", response_model=APIResponse)
async def add_skill(
    body: UserSkillCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a skill to the user's profile."""
    # Check skill exists
    skill_result = await db.execute(select(Skill).where(Skill.id == body.skill_id))
    if not skill_result.scalar_one_or_none():
        raise NotFoundException("Skill")

    # Check not already added
    existing = await db.execute(
        select(UserSkill).where(
            UserSkill.user_id == current_user.id,
            UserSkill.skill_id == body.skill_id,
        )
    )
    if existing.scalar_one_or_none():
        return APIResponse(success=False, errors=[{"message": "Skill already added", "code": "DUPLICATE_SKILL"}])

    user_skill = UserSkill(
        user_id=current_user.id,
        skill_id=body.skill_id,
        visibility=body.visibility,
    )
    db.add(user_skill)
    await db.flush()
    return APIResponse(success=True, data={"id": str(user_skill.id), "message": "Skill added"})


@router.delete("/profile/me/skills/{skill_id}", response_model=APIResponse)
async def remove_skill(
    skill_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove a skill from the user's profile."""
    result = await db.execute(
        select(UserSkill).where(UserSkill.id == skill_id, UserSkill.user_id == current_user.id)
    )
    user_skill = result.scalar_one_or_none()
    if not user_skill:
        raise NotFoundException("UserSkill")
    await db.delete(user_skill)
    return APIResponse(success=True, data={"message": "Skill removed"})
