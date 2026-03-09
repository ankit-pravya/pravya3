"""Education & Certifications API routes."""

from uuid import UUID
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import NotFoundException
from app.models.education import Education
from app.models.certification import Certification
from app.models.user import User
from app.schemas.profile import (
    EducationCreate, EducationUpdate, CertificationCreate, CertificationUpdate,
)
from app.schemas.user import APIResponse

education_router = APIRouter(prefix="/profile/me/education", tags=["Education"])
certification_router = APIRouter(prefix="/profile/me/certifications", tags=["Certifications"])


# ─── Education ────────────────────────────────────────────
@education_router.get("", response_model=APIResponse)
async def list_education(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Education).where(Education.user_id == current_user.id).order_by(Education.sort_order)
    )
    items = result.scalars().all()
    data = [
        {
            "id": str(e.id), "institution_name": e.institution_name, "degree": e.degree,
            "field_of_study": e.field_of_study, "gpa": float(e.gpa) if e.gpa else None,
            "show_gpa": e.show_gpa,
            "start_date": e.start_date.isoformat() if e.start_date else None,
            "end_date": e.end_date.isoformat() if e.end_date else None,
            "is_current": e.is_current, "description": e.description,
        }
        for e in items
    ]
    return APIResponse(success=True, data=data)


@education_router.post("", response_model=APIResponse)
async def add_education(body: EducationCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    edu = Education(user_id=current_user.id, **body.model_dump())
    db.add(edu)
    await db.flush()
    return APIResponse(success=True, data={"id": str(edu.id), "message": "Education added"})


@education_router.put("/{edu_id}", response_model=APIResponse)
async def update_education(edu_id: UUID, body: EducationUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Education).where(Education.id == edu_id, Education.user_id == current_user.id))
    edu = result.scalar_one_or_none()
    if not edu:
        raise NotFoundException("Education")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(edu, key, value)
    return APIResponse(success=True, data={"message": "Education updated"})


@education_router.delete("/{edu_id}", response_model=APIResponse)
async def delete_education(edu_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Education).where(Education.id == edu_id, Education.user_id == current_user.id))
    edu = result.scalar_one_or_none()
    if not edu:
        raise NotFoundException("Education")
    await db.delete(edu)
    return APIResponse(success=True, data={"message": "Education deleted"})


# ─── Certifications ───────────────────────────────────────
@certification_router.get("", response_model=APIResponse)
async def list_certifications(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Certification).where(Certification.user_id == current_user.id).order_by(Certification.issue_date.desc()))
    items = result.scalars().all()
    data = [
        {
            "id": str(c.id), "name": c.name, "issuing_organization": c.issuing_organization,
            "issue_date": c.issue_date.isoformat() if c.issue_date else None,
            "expiry_date": c.expiry_date.isoformat() if c.expiry_date else None,
            "credential_id": c.credential_id, "credential_url": c.credential_url,
            "is_verified": c.is_verified,
        }
        for c in items
    ]
    return APIResponse(success=True, data=data)


@certification_router.post("", response_model=APIResponse)
async def add_certification(body: CertificationCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cert = Certification(user_id=current_user.id, **body.model_dump())
    db.add(cert)
    await db.flush()
    return APIResponse(success=True, data={"id": str(cert.id), "message": "Certification added"})


@certification_router.put("/{cert_id}", response_model=APIResponse)
async def update_certification(cert_id: UUID, body: CertificationUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Certification).where(Certification.id == cert_id, Certification.user_id == current_user.id))
    cert = result.scalar_one_or_none()
    if not cert:
        raise NotFoundException("Certification")
    for key, value in body.model_dump(exclude_unset=True).items():
        setattr(cert, key, value)
    return APIResponse(success=True, data={"message": "Certification updated"})


@certification_router.delete("/{cert_id}", response_model=APIResponse)
async def delete_certification(cert_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Certification).where(Certification.id == cert_id, Certification.user_id == current_user.id))
    cert = result.scalar_one_or_none()
    if not cert:
        raise NotFoundException("Certification")
    await db.delete(cert)
    return APIResponse(success=True, data={"message": "Certification deleted"})
