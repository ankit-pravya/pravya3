"""Search API - users, skills, full-text."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_optional_user
from app.models.user import User
from app.models.skill import Skill, UserSkill
from app.schemas.user import APIResponse, PaginationMeta
from app.utils.pagination import paginate

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("/users", response_model=APIResponse)
async def search_users(
    q: str = Query(..., min_length=2),
    skills: str | None = None,
    location: str | None = None,
    is_open_to_work: bool | None = None,
    is_hiring: bool | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search users by name, title, company, skills, location."""
    query = select(User).where(User.account_status == "active")

    # Text search
    query = query.where(
        or_(
            User.full_name.ilike(f"%{q}%"),
            User.professional_title.ilike(f"%{q}%"),
            User.current_company.ilike(f"%{q}%"),
            User.username.ilike(f"%{q}%"),
        )
    )

    if location:
        query = query.where(User.location.ilike(f"%{location}%"))
    if is_open_to_work is not None:
        query = query.where(User.is_open_to_work == is_open_to_work)
    if is_hiring is not None:
        query = query.where(User.is_hiring == is_hiring)

    query = query.order_by(User.profile_completeness.desc())
    result = await paginate(db, query, page, per_page)

    data = [
        {
            "id": str(u.id),
            "full_name": u.full_name,
            "username": u.username,
            "professional_title": u.professional_title,
            "current_company": u.current_company,
            "location": u.location,
            "profile_photo_url": u.profile_photo_url,
            "is_verified": u.is_verified,
            "is_open_to_work": u.is_open_to_work,
            "is_hiring": u.is_hiring,
        }
        for u in result.items
    ]

    return APIResponse(
        success=True, data=data,
        meta=PaginationMeta(page=result.page, per_page=result.per_page, total=result.total, total_pages=result.total_pages),
    )


@router.get("/skills", response_model=APIResponse)
async def search_skills(
    q: str = Query(..., min_length=1),
    category: str | None = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Search the skills catalog."""
    query = select(Skill).where(Skill.is_active == True, Skill.name.ilike(f"%{q}%"))
    if category:
        query = query.where(Skill.category == category)
    query = query.order_by(Skill.name)

    result = await paginate(db, query, page, per_page)
    data = [
        {"id": str(s.id), "name": s.name, "slug": s.slug, "category": s.category.value}
        for s in result.items
    ]
    return APIResponse(
        success=True, data=data,
        meta=PaginationMeta(page=result.page, per_page=result.per_page, total=result.total, total_pages=result.total_pages),
    )
