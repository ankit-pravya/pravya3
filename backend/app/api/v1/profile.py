"""Profile API routes."""

from fastapi import APIRouter, Depends, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user, get_optional_user
from app.exceptions import FileTooLargeException, ValidationException
from app.models.user import User
from app.schemas.user import APIResponse, ProfileUpdate
from app.services.profile_service import ProfileService
from app.utils.s3 import upload_file_to_s3, validate_image_file

settings = get_settings()
router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("/me", response_model=APIResponse)
async def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get the current user's full profile."""
    service = ProfileService(db)
    user = await service.get_profile(current_user.id)
    return APIResponse(
        success=True,
        data={
            "id": str(user.id),
            "email": user.email,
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
            "phone": user.phone,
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
        },
    )


@router.put("/me", response_model=APIResponse)
async def update_my_profile(
    body: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Update the current user's profile."""
    service = ProfileService(db)
    user = await service.update_profile(current_user, body.model_dump(exclude_unset=True))
    return APIResponse(success=True, data={"message": "Profile updated", "profile_completeness": user.profile_completeness})


@router.get("/me/completeness", response_model=APIResponse)
async def get_completeness(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get profile completeness breakdown."""
    service = ProfileService(db)
    result = await service.get_completeness_breakdown(current_user)
    return APIResponse(success=True, data=result)


@router.post("/me/photo", response_model=APIResponse)
async def upload_profile_photo(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload a profile photo."""
    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise FileTooLargeException(settings.MAX_FILE_SIZE_MB)
    if not validate_image_file(content, file.content_type or ""):
        raise ValidationException("Invalid image file type", field="file")

    url = await upload_file_to_s3(content, file.content_type, f"profiles/{current_user.id}/avatar")
    current_user.profile_photo_url = url
    return APIResponse(success=True, data={"profile_photo_url": url})


@router.post("/me/banner", response_model=APIResponse)
async def upload_banner(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Upload a banner image."""
    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE_MB * 1024 * 1024:
        raise FileTooLargeException(settings.MAX_FILE_SIZE_MB)
    if not validate_image_file(content, file.content_type or ""):
        raise ValidationException("Invalid image file type", field="file")

    url = await upload_file_to_s3(content, file.content_type, f"profiles/{current_user.id}/banner")
    current_user.banner_image_url = url
    return APIResponse(success=True, data={"banner_image_url": url})


@router.delete("/me/photo", response_model=APIResponse)
async def delete_photo(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove profile photo."""
    current_user.profile_photo_url = None
    return APIResponse(success=True, data={"message": "Photo removed"})


@router.get("/{username}", response_model=APIResponse)
async def get_public_profile(
    username: str,
    viewer: User | None = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get a user's public profile (privacy-filtered)."""
    service = ProfileService(db)
    data = await service.get_public_profile(username, viewer)
    return APIResponse(success=True, data=data)
