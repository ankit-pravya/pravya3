"""Email verification and password reset routes."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import NotFoundException, ValidationException
from app.models.user import User
from app.schemas.user import APIResponse
from app.utils.cache import cache_get, cache_set, cache_delete
from app.utils.security import generate_email_verification_token, generate_password_reset_token, hash_password

settings = get_settings()
router = APIRouter(prefix="/auth", tags=["Email Verification"])


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


@router.post("/send-verification", response_model=APIResponse)
async def send_verification_email(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send email verification link to the current user."""
    if current_user.email_verified:
        return APIResponse(success=True, data={"message": "Email already verified"})

    token = generate_email_verification_token()
    # Store token in Redis with 24h TTL
    await cache_set(f"email_verify:{token}", str(current_user.id), ttl=86400)

    # Queue email via Celery
    from app.tasks.worker import send_verification_email as send_email_task
    send_email_task.delay(current_user.email, current_user.full_name, token)

    return APIResponse(success=True, data={"message": "Verification email sent"})


@router.post("/verify-email", response_model=APIResponse)
async def verify_email(token: str = Query(...), db: AsyncSession = Depends(get_db)):
    """Verify email address using the token from the verification link."""
    user_id = await cache_get(f"email_verify:{token}")
    if not user_id:
        raise ValidationException("Invalid or expired verification token", field="token")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise NotFoundException("User")

    user.email_verified = True
    await cache_delete(f"email_verify:{token}")

    return APIResponse(success=True, data={"message": "Email verified successfully"})


@router.post("/forgot-password", response_model=APIResponse)
async def forgot_password(body: PasswordResetRequest, db: AsyncSession = Depends(get_db)):
    """Send password reset link. Always returns success to prevent email enumeration."""
    result = await db.execute(select(User).where(User.email == body.email))
    user = result.scalar_one_or_none()

    if user:
        token = generate_password_reset_token()
        await cache_set(f"pwd_reset:{token}", str(user.id), ttl=3600)  # 1 hour

        from app.tasks.worker import send_email
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        send_email.delay(
            user.email,
            "Reset your Pravya password",
            f'<p>Hi {user.full_name},</p><p>Click <a href="{reset_url}">here</a> to reset your password. This link expires in 1 hour.</p>',
        )

    return APIResponse(success=True, data={"message": "If an account exists, a reset email has been sent"})


@router.post("/reset-password", response_model=APIResponse)
async def reset_password(body: PasswordResetConfirm, db: AsyncSession = Depends(get_db)):
    """Reset password using the token from the reset email."""
    user_id = await cache_get(f"pwd_reset:{body.token}")
    if not user_id:
        raise ValidationException("Invalid or expired reset token", field="token")

    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise NotFoundException("User")

    user.password_hash = hash_password(body.new_password)
    await cache_delete(f"pwd_reset:{body.token}")

    # Revoke all existing refresh tokens for security
    from app.services.auth_service import AuthService
    auth_service = AuthService(db)
    await auth_service.logout_all(user.id)

    return APIResponse(success=True, data={"message": "Password reset successfully. Please log in."})


@router.post("/change-password", response_model=APIResponse)
async def change_password(
    body: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change password for the authenticated user."""
    from app.utils.security import verify_password
    if not current_user.password_hash or not verify_password(body.current_password, current_user.password_hash):
        raise ValidationException("Current password is incorrect", field="current_password")

    current_user.password_hash = hash_password(body.new_password)
    return APIResponse(success=True, data={"message": "Password changed successfully"})
