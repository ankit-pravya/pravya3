"""Authentication service - register, login, token management."""

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.exceptions import (
    DuplicateException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)
from app.models.activity import ProfilePrivacySettings, RefreshToken
from app.models.user import User
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)

settings = get_settings()


class AuthService:
    """Handles authentication business logic."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def register(
        self, email: str, password: str, full_name: str, username: str
    ) -> dict:
        """Register a new user."""
        # Check duplicate email
        result = await self.db.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            raise DuplicateException("email")

        # Check duplicate username
        result = await self.db.execute(select(User).where(User.username == username))
        if result.scalar_one_or_none():
            raise DuplicateException("username")

        # Create user
        user = User(
            email=email,
            password_hash=hash_password(password),
            full_name=full_name,
            username=username,
        )
        self.db.add(user)
        await self.db.flush()

        # Create default privacy settings
        privacy = ProfilePrivacySettings(user_id=user.id)
        self.db.add(privacy)
        await self.db.flush()

        # Generate tokens
        access_token = create_access_token(str(user.id))
        raw_refresh, token_hash, expires_at = create_refresh_token(str(user.id))

        refresh_token_obj = RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        self.db.add(refresh_token_obj)

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    async def login(self, email: str, password: str, ip_address: str | None = None, device_info: str | None = None) -> dict:
        """Authenticate user with email/password."""
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not user.password_hash:
            raise UnauthorizedException("Invalid email or password")

        if not verify_password(password, user.password_hash):
            raise UnauthorizedException("Invalid email or password")

        if user.account_status.value != "active":
            raise ForbiddenException("Account is not active")

        # Check active session count
        active_count_result = await self.db.execute(
            select(func.count(RefreshToken.id)).where(
                RefreshToken.user_id == user.id,
                RefreshToken.is_revoked == False,
                RefreshToken.expires_at > datetime.now(timezone.utc),
            )
        )
        active_sessions = active_count_result.scalar() or 0
        if active_sessions >= settings.MAX_ACTIVE_SESSIONS:
            # Revoke oldest session
            oldest = await self.db.execute(
                select(RefreshToken)
                .where(RefreshToken.user_id == user.id, RefreshToken.is_revoked == False)
                .order_by(RefreshToken.created_at.asc())
                .limit(1)
            )
            oldest_token = oldest.scalar_one_or_none()
            if oldest_token:
                oldest_token.is_revoked = True

        # Generate tokens
        access_token = create_access_token(str(user.id))
        raw_refresh, token_hash, expires_at = create_refresh_token(str(user.id))

        refresh_token_obj = RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            device_info=device_info,
            ip_address=ip_address,
            expires_at=expires_at,
        )
        self.db.add(refresh_token_obj)

        # Update last login
        user.last_login_at = datetime.now(timezone.utc)

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    async def refresh_access_token(self, raw_refresh_token: str) -> dict:
        """Refresh the access token using a valid refresh token."""
        token_hash = hash_refresh_token(raw_refresh_token)

        result = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.token_hash == token_hash,
                RefreshToken.is_revoked == False,
            )
        )
        refresh_token = result.scalar_one_or_none()

        if not refresh_token:
            raise UnauthorizedException("Invalid refresh token")

        if refresh_token.expires_at < datetime.now(timezone.utc):
            refresh_token.is_revoked = True
            raise UnauthorizedException("Refresh token expired")

        # Rotate: revoke old, issue new
        refresh_token.is_revoked = True

        new_access = create_access_token(str(refresh_token.user_id))
        new_raw, new_hash, new_expires = create_refresh_token(str(refresh_token.user_id))

        new_refresh_obj = RefreshToken(
            user_id=refresh_token.user_id,
            token_hash=new_hash,
            device_info=refresh_token.device_info,
            ip_address=refresh_token.ip_address,
            expires_at=new_expires,
        )
        self.db.add(new_refresh_obj)

        return {
            "access_token": new_access,
            "refresh_token": new_raw,
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }

    async def logout(self, raw_refresh_token: str) -> None:
        """Revoke a refresh token."""
        token_hash = hash_refresh_token(raw_refresh_token)
        result = await self.db.execute(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        )
        token = result.scalar_one_or_none()
        if token:
            token.is_revoked = True

    async def logout_all(self, user_id: UUID) -> None:
        """Revoke all refresh tokens for a user."""
        result = await self.db.execute(
            select(RefreshToken).where(
                RefreshToken.user_id == user_id,
                RefreshToken.is_revoked == False,
            )
        )
        tokens = result.scalars().all()
        for token in tokens:
            token.is_revoked = True
