"""OAuth service — GitHub & Google login, token exchange, profile auto-population."""

import secrets
from datetime import datetime, timezone
from typing import Any, Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.exceptions import UnauthorizedException, DuplicateException, ValidationException
from app.models.activity import OAuthAccount, OAuthProvider, ProfilePrivacySettings
from app.models.user import User
from app.utils.security import create_access_token, create_refresh_token
from app.models.activity import RefreshToken

settings = get_settings()


class OAuthService:
    """Handles OAuth authentication flows for GitHub and Google."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # ─── GITHUB ──────────────────────────────────────

    def get_github_auth_url(self, state: Optional[str] = None) -> str:
        """Generate GitHub OAuth authorization URL."""
        state = state or secrets.token_urlsafe(32)
        return (
            f"https://github.com/login/oauth/authorize"
            f"?client_id={settings.GITHUB_CLIENT_ID}"
            f"&redirect_uri={settings.FRONTEND_URL}/auth/callback/github"
            f"&scope=read:user user:email read:org repo"
            f"&state={state}"
        )

    async def github_callback(self, code: str, ip: Optional[str] = None, device: Optional[str] = None) -> dict:
        """Exchange GitHub auth code for tokens and create/link account."""
        # 1. Exchange code for access token
        async with httpx.AsyncClient() as client:
            token_resp = await client.post(
                "https://github.com/login/oauth/access_token",
                json={
                    "client_id": settings.GITHUB_CLIENT_ID,
                    "client_secret": settings.GITHUB_CLIENT_SECRET,
                    "code": code,
                    "redirect_uri": f"{settings.FRONTEND_URL}/auth/callback/github",
                },
                headers={"Accept": "application/json"},
                timeout=15.0,
            )
            token_data = token_resp.json()

        if "error" in token_data:
            raise UnauthorizedException(f"GitHub auth failed: {token_data.get('error_description', token_data['error'])}")

        gh_access_token = token_data["access_token"]
        gh_scope = token_data.get("scope", "")

        # 2. Fetch GitHub user profile
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {gh_access_token}", "Accept": "application/json"}
            user_resp = await client.get("https://api.github.com/user", headers=headers, timeout=10.0)
            gh_user = user_resp.json()

            # Fetch primary email
            email_resp = await client.get("https://api.github.com/user/emails", headers=headers, timeout=10.0)
            emails = email_resp.json()
            primary_email = next((e["email"] for e in emails if e.get("primary") and e.get("verified")), None)
            if not primary_email:
                primary_email = next((e["email"] for e in emails if e.get("verified")), gh_user.get("email"))

        if not primary_email:
            raise ValidationException("No verified email found on GitHub account", field="email")

        gh_id = str(gh_user["id"])
        gh_username = gh_user.get("login", "")
        gh_name = gh_user.get("name") or gh_username
        gh_avatar = gh_user.get("avatar_url")
        gh_bio = gh_user.get("bio", "")
        gh_location = gh_user.get("location", "")
        gh_blog = gh_user.get("blog", "")
        gh_company = gh_user.get("company", "")

        # 3. Check if OAuth account already linked
        existing_oauth = await self.db.execute(
            select(OAuthAccount).where(
                OAuthAccount.provider == OAuthProvider.GITHUB,
                OAuthAccount.provider_user_id == gh_id,
            )
        )
        oauth_account = existing_oauth.scalar_one_or_none()

        if oauth_account:
            # Existing user — update token and login
            oauth_account.access_token = gh_access_token
            oauth_account.profile_data = gh_user

            result = await self.db.execute(select(User).where(User.id == oauth_account.user_id))
            user = result.scalar_one()
            user.last_login_at = datetime.now(timezone.utc)
        else:
            # Check if email already registered
            existing_user = await self.db.execute(select(User).where(User.email == primary_email))
            user = existing_user.scalar_one_or_none()

            if user:
                # Link GitHub to existing account
                new_oauth = OAuthAccount(
                    user_id=user.id,
                    provider=OAuthProvider.GITHUB,
                    provider_user_id=gh_id,
                    access_token=gh_access_token,
                    profile_data=gh_user,
                )
                self.db.add(new_oauth)
                user.last_login_at = datetime.now(timezone.utc)
                if not user.profile_photo_url and gh_avatar:
                    user.profile_photo_url = gh_avatar
                if not user.github_url:
                    user.github_url = f"https://github.com/{gh_username}"
            else:
                # Create brand new user
                username = await self._generate_unique_username(gh_username)
                user = User(
                    email=primary_email,
                    full_name=gh_name,
                    username=username,
                    profile_photo_url=gh_avatar,
                    bio=gh_bio[:5000] if gh_bio else None,
                    location=gh_location or None,
                    current_company=gh_company.lstrip("@") if gh_company else None,
                    website_url=gh_blog or None,
                    github_url=f"https://github.com/{gh_username}",
                    email_verified=True,
                    is_verified=False,
                    last_login_at=datetime.now(timezone.utc),
                )
                self.db.add(user)
                await self.db.flush()

                # Create OAuth link
                new_oauth = OAuthAccount(
                    user_id=user.id,
                    provider=OAuthProvider.GITHUB,
                    provider_user_id=gh_id,
                    access_token=gh_access_token,
                    profile_data=gh_user,
                )
                self.db.add(new_oauth)

                # Create default privacy settings
                self.db.add(ProfilePrivacySettings(user_id=user.id))

        # 4. Generate JWT tokens
        access_token = create_access_token(str(user.id))
        raw_refresh, token_hash, expires_at = create_refresh_token(str(user.id))
        self.db.add(RefreshToken(
            user_id=user.id, token_hash=token_hash,
            device_info=device, ip_address=ip, expires_at=expires_at,
        ))

        is_new_user = oauth_account is None and existing_user is None if 'existing_user' in dir() else oauth_account is None

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "is_new_user": is_new_user,
            "github_access_token": gh_access_token,
        }

    # ─── GOOGLE ──────────────────────────────────────

    def get_google_auth_url(self, state: Optional[str] = None) -> str:
        """Generate Google OAuth authorization URL."""
        state = state or secrets.token_urlsafe(32)
        return (
            f"https://accounts.google.com/o/oauth2/v2/auth"
            f"?client_id={settings.GOOGLE_CLIENT_ID}"
            f"&redirect_uri={settings.FRONTEND_URL}/auth/callback/google"
            f"&response_type=code"
            f"&scope=openid email profile"
            f"&state={state}"
            f"&access_type=offline"
            f"&prompt=consent"
        )

    async def google_callback(self, code: str, ip: Optional[str] = None, device: Optional[str] = None) -> dict:
        """Exchange Google auth code for tokens and create/link account."""
        # 1. Exchange code for tokens
        async with httpx.AsyncClient() as client:
            token_resp = await client.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": settings.GOOGLE_CLIENT_ID,
                    "client_secret": settings.GOOGLE_CLIENT_SECRET,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": f"{settings.FRONTEND_URL}/auth/callback/google",
                },
                timeout=15.0,
            )
            token_data = token_resp.json()

        if "error" in token_data:
            raise UnauthorizedException(f"Google auth failed: {token_data.get('error_description', 'Unknown error')}")

        google_access_token = token_data["access_token"]
        google_refresh = token_data.get("refresh_token")

        # 2. Fetch Google user info
        async with httpx.AsyncClient() as client:
            userinfo_resp = await client.get(
                "https://www.googleapis.com/oauth2/v2/userinfo",
                headers={"Authorization": f"Bearer {google_access_token}"},
                timeout=10.0,
            )
            google_user = userinfo_resp.json()

        google_id = google_user["id"]
        email = google_user.get("email")
        name = google_user.get("name", "")
        picture = google_user.get("picture")

        if not email:
            raise ValidationException("No email from Google", field="email")

        # 3. Check existing OAuth link
        existing_oauth = await self.db.execute(
            select(OAuthAccount).where(
                OAuthAccount.provider == OAuthProvider.GOOGLE,
                OAuthAccount.provider_user_id == google_id,
            )
        )
        oauth_account = existing_oauth.scalar_one_or_none()

        if oauth_account:
            oauth_account.access_token = google_access_token
            if google_refresh:
                oauth_account.refresh_token = google_refresh
            oauth_account.profile_data = google_user

            result = await self.db.execute(select(User).where(User.id == oauth_account.user_id))
            user = result.scalar_one()
            user.last_login_at = datetime.now(timezone.utc)
            is_new_user = False
        else:
            existing_user_result = await self.db.execute(select(User).where(User.email == email))
            user = existing_user_result.scalar_one_or_none()

            if user:
                self.db.add(OAuthAccount(
                    user_id=user.id, provider=OAuthProvider.GOOGLE,
                    provider_user_id=google_id, access_token=google_access_token,
                    refresh_token=google_refresh, profile_data=google_user,
                ))
                user.last_login_at = datetime.now(timezone.utc)
                if not user.profile_photo_url and picture:
                    user.profile_photo_url = picture
                is_new_user = False
            else:
                username = await self._generate_unique_username(name.lower().replace(" ", ""))
                user = User(
                    email=email, full_name=name, username=username,
                    profile_photo_url=picture, email_verified=True,
                    last_login_at=datetime.now(timezone.utc),
                )
                self.db.add(user)
                await self.db.flush()
                self.db.add(OAuthAccount(
                    user_id=user.id, provider=OAuthProvider.GOOGLE,
                    provider_user_id=google_id, access_token=google_access_token,
                    refresh_token=google_refresh, profile_data=google_user,
                ))
                self.db.add(ProfilePrivacySettings(user_id=user.id))
                is_new_user = True

        # 4. Generate JWT
        access_token = create_access_token(str(user.id))
        raw_refresh, token_hash, expires_at = create_refresh_token(str(user.id))
        self.db.add(RefreshToken(
            user_id=user.id, token_hash=token_hash,
            device_info=device, ip_address=ip, expires_at=expires_at,
        ))

        return {
            "user": user,
            "access_token": access_token,
            "refresh_token": raw_refresh,
            "expires_in": settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "is_new_user": is_new_user,
        }

    # ─── Helpers ─────────────────────────────────────

    async def _generate_unique_username(self, base: str) -> str:
        """Generate a unique username from a base string."""
        import re
        base = re.sub(r"[^a-zA-Z0-9_-]", "", base)[:80] or "user"
        username = base
        counter = 1
        while True:
            result = await self.db.execute(select(User).where(User.username == username))
            if not result.scalar_one_or_none():
                return username
            username = f"{base}{counter}"
            counter += 1
