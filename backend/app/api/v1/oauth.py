"""OAuth API routes — GitHub & Google login flows."""

from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import APIResponse
from app.services.oauth_service import OAuthService

router = APIRouter(prefix="/auth/oauth", tags=["OAuth"])


@router.get("/github/url", response_model=APIResponse)
async def github_auth_url(db: AsyncSession = Depends(get_db)):
    """Get GitHub OAuth authorization URL."""
    service = OAuthService(db)
    url = service.get_github_auth_url()
    return APIResponse(success=True, data={"url": url})


@router.post("/github/callback", response_model=APIResponse)
async def github_callback(
    code: str = Query(...),
    request: Request = None,
    db: AsyncSession = Depends(get_db),
):
    """Exchange GitHub auth code for JWT tokens. Creates or links account."""
    service = OAuthService(db)
    ip = request.client.host if request and request.client else None
    device = request.headers.get("user-agent") if request else None
    result = await service.github_callback(code, ip, device)

    user = result["user"]
    return APIResponse(
        success=True,
        data={
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "token_type": "bearer",
            "expires_in": result["expires_in"],
            "is_new_user": result["is_new_user"],
            "github_access_token": result.get("github_access_token"),
            "user": {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "username": user.username,
                "profile_photo_url": user.profile_photo_url,
            },
        },
    )


@router.get("/google/url", response_model=APIResponse)
async def google_auth_url(db: AsyncSession = Depends(get_db)):
    """Get Google OAuth authorization URL."""
    service = OAuthService(db)
    url = service.get_google_auth_url()
    return APIResponse(success=True, data={"url": url})


@router.post("/google/callback", response_model=APIResponse)
async def google_callback(
    code: str = Query(...),
    request: Request = None,
    db: AsyncSession = Depends(get_db),
):
    """Exchange Google auth code for JWT tokens. Creates or links account."""
    service = OAuthService(db)
    ip = request.client.host if request and request.client else None
    device = request.headers.get("user-agent") if request else None
    result = await service.google_callback(code, ip, device)

    user = result["user"]
    return APIResponse(
        success=True,
        data={
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "token_type": "bearer",
            "expires_in": result["expires_in"],
            "is_new_user": result["is_new_user"],
            "user": {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "username": user.username,
                "profile_photo_url": user.profile_photo_url,
            },
        },
    )


@router.get("/accounts", response_model=APIResponse)
async def list_linked_accounts(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all OAuth accounts linked to the current user."""
    from sqlalchemy import select
    from app.models.activity import OAuthAccount
    result = await db.execute(select(OAuthAccount).where(OAuthAccount.user_id == current_user.id))
    accounts = result.scalars().all()
    return APIResponse(
        success=True,
        data=[
            {
                "provider": a.provider.value,
                "provider_user_id": a.provider_user_id,
                "created_at": a.created_at.isoformat(),
            }
            for a in accounts
        ],
    )
