"""Portfolio API routes."""

from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import NotFoundException
from app.models.portfolio import PortfolioProject
from app.models.user import User
from app.schemas.profile import PortfolioCreate, PortfolioUpdate
from app.schemas.user import APIResponse

router = APIRouter(prefix="/profile/me/portfolio", tags=["Portfolio"])


@router.get("", response_model=APIResponse)
async def list_projects(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(PortfolioProject).where(PortfolioProject.user_id == current_user.id).order_by(PortfolioProject.sort_order)
    )
    items = result.scalars().all()
    data = [
        {
            "id": str(p.id), "title": p.title, "description": p.description,
            "project_type": p.project_type.value if p.project_type else None,
            "technologies": [str(t) for t in (p.technologies or [])],
            "live_url": p.live_url, "github_url": p.github_url,
            "screenshots": p.screenshots, "impact_metrics": p.impact_metrics,
            "start_date": p.start_date.isoformat() if p.start_date else None,
            "end_date": p.end_date.isoformat() if p.end_date else None,
            "is_featured": p.is_featured,
        }
        for p in items
    ]
    return APIResponse(success=True, data=data)


@router.post("", response_model=APIResponse)
async def add_project(body: PortfolioCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    project = PortfolioProject(user_id=current_user.id, **body.model_dump())
    db.add(project)
    await db.flush()
    return APIResponse(success=True, data={"id": str(project.id), "message": "Project added"})


@router.put("/{project_id}", response_model=APIResponse)
async def update_project(project_id: UUID, body: PortfolioUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PortfolioProject).where(PortfolioProject.id == project_id, PortfolioProject.user_id == current_user.id))
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundException("Project")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(project, key, value)
    return APIResponse(success=True, data={"message": "Project updated"})


@router.delete("/{project_id}", response_model=APIResponse)
async def delete_project(project_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(PortfolioProject).where(PortfolioProject.id == project_id, PortfolioProject.user_id == current_user.id))
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundException("Project")
    await db.delete(project)
    return APIResponse(success=True, data={"message": "Project deleted"})
