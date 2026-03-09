"""Authentication API routes."""

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import (
    APIResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=APIResponse)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user account."""
    service = AuthService(db)
    result = await service.register(
        email=body.email,
        password=body.password,
        full_name=body.full_name,
        username=body.username,
    )
    return APIResponse(
        success=True,
        data={
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "token_type": "bearer",
            "expires_in": result["expires_in"],
            "user": {
                "id": str(result["user"].id),
                "email": result["user"].email,
                "full_name": result["user"].full_name,
                "username": result["user"].username,
            },
        },
    )


@router.post("/login", response_model=APIResponse)
async def login(body: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    """Login with email and password."""
    service = AuthService(db)
    ip = request.client.host if request.client else None
    device = request.headers.get("user-agent")
    result = await service.login(body.email, body.password, ip, device)
    return APIResponse(
        success=True,
        data={
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "token_type": "bearer",
            "expires_in": result["expires_in"],
            "user": {
                "id": str(result["user"].id),
                "email": result["user"].email,
                "full_name": result["user"].full_name,
                "username": result["user"].username,
                "profile_photo_url": result["user"].profile_photo_url,
            },
        },
    )


@router.post("/refresh", response_model=APIResponse)
async def refresh_token(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """Refresh an access token."""
    service = AuthService(db)
    result = await service.refresh_access_token(body.refresh_token)
    return APIResponse(
        success=True,
        data={
            "access_token": result["access_token"],
            "refresh_token": result["refresh_token"],
            "token_type": "bearer",
            "expires_in": result["expires_in"],
        },
    )


@router.post("/logout", response_model=APIResponse)
async def logout(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """Logout and revoke refresh token."""
    service = AuthService(db)
    await service.logout(body.refresh_token)
    return APIResponse(success=True, data={"message": "Logged out successfully"})


@router.post("/logout-all", response_model=APIResponse)
async def logout_all(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Logout from all devices."""
    service = AuthService(db)
    await service.logout_all(current_user.id)
    return APIResponse(success=True, data={"message": "Logged out from all devices"})
