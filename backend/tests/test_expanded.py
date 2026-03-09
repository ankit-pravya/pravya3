"""Expanded tests — OAuth, onboarding, extended profile, email verification, search, connections."""

import pytest
from httpx import AsyncClient
from unittest.mock import patch, AsyncMock


@pytest.mark.asyncio
class TestOAuth:
    """OAuth endpoint tests."""

    async def test_github_auth_url(self, client: AsyncClient):
        response = await client.get("/api/v1/auth/oauth/github/url")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "github.com" in data["data"]["url"]

    async def test_google_auth_url(self, client: AsyncClient):
        response = await client.get("/api/v1/auth/oauth/google/url")
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "accounts.google.com" in data["data"]["url"]

    async def test_github_callback_no_code(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/oauth/github/callback")
        assert response.status_code == 422  # Missing required query param

    async def test_google_callback_no_code(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/oauth/google/callback")
        assert response.status_code == 422

    async def test_list_linked_accounts_unauthorized(self, client: AsyncClient):
        response = await client.get("/api/v1/auth/oauth/accounts")
        assert response.status_code == 401

    async def test_list_linked_accounts(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/auth/oauth/accounts", headers=auth_headers)
        assert response.status_code == 200
        assert response.json()["success"] is True


@pytest.mark.asyncio
class TestOnboarding:
    """Onboarding wizard tests."""

    async def test_update_profile_step(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/onboarding/step/profile", headers=auth_headers, json={
            "full_name": "Test User Updated",
            "username": "testuser",
            "professional_title": "Engineer",
            "location": "Bengaluru",
        })
        assert response.status_code == 200
        assert response.json()["success"] is True

    async def test_update_skills_step(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/onboarding/step/skills", headers=auth_headers, json={
            "skill_slugs": ["python", "javascript", "react"],
        })
        assert response.status_code == 200

    async def test_update_career_step(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/onboarding/step/career", headers=auth_headers, json={
            "target_companies": ["Google", "Meta"],
            "desired_role": "Senior Engineer",
            "career_goal": "faang",
            "timeline": "6-12 months",
        })
        assert response.status_code == 200

    async def test_update_monetization_step(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/onboarding/step/monetization", headers=auth_headers, json={
            "want_to_monetize": True,
            "services": ["interview", "review"],
            "hourly_rate": 150,
        })
        assert response.status_code == 200

    async def test_update_preferences_step(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/onboarding/step/preferences", headers=auth_headers, json={
            "is_open_to_work": True,
            "is_open_to_collab": True,
            "is_hiring": False,
            "interests": ["AI/ML", "System Design"],
        })
        assert response.status_code == 200

    async def test_complete_onboarding(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/onboarding/complete", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "profile_completeness" in data["data"]

    async def test_import_github_no_account(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/onboarding/import-github", headers=auth_headers)
        assert response.status_code == 200
        # Should return error since no GitHub account is linked in test
        assert "error" in response.json().get("data", {}) or response.json()["success"] is True


@pytest.mark.asyncio
class TestEmailVerification:
    """Email verification and password reset tests."""

    async def test_send_verification_requires_auth(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/send-verification")
        assert response.status_code == 401

    async def test_verify_email_invalid_token(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/verify-email?token=invalid")
        assert response.status_code == 422

    async def test_forgot_password(self, client: AsyncClient, test_user):
        response = await client.post("/api/v1/auth/forgot-password", json={
            "email": "test@pravya.com",
        })
        assert response.status_code == 200
        # Always returns success to prevent email enumeration
        assert response.json()["success"] is True

    async def test_forgot_password_nonexistent(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/forgot-password", json={
            "email": "nonexistent@pravya.com",
        })
        assert response.status_code == 200  # Still returns success

    async def test_reset_password_invalid_token(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/reset-password", json={
            "token": "invalid",
            "new_password": "NewSecure123!",
        })
        assert response.status_code == 422

    async def test_change_password_wrong_current(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/auth/change-password", headers=auth_headers, json={
            "current_password": "WrongPassword123!",
            "new_password": "NewSecure123!",
        })
        assert response.status_code == 422


@pytest.mark.asyncio
class TestSearch:
    """Search endpoint tests."""

    async def test_search_users(self, client: AsyncClient, test_user):
        response = await client.get("/api/v1/search/users?q=test")
        assert response.status_code == 200
        assert response.json()["success"] is True

    async def test_search_users_too_short(self, client: AsyncClient):
        response = await client.get("/api/v1/search/users?q=t")
        assert response.status_code == 422

    async def test_search_skills(self, client: AsyncClient):
        response = await client.get("/api/v1/search/skills?q=python")
        assert response.status_code == 200


@pytest.mark.asyncio
class TestConnections:
    """Connection endpoint tests."""

    async def test_list_connections(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/connections", headers=auth_headers)
        assert response.status_code == 200

    async def test_pending_requests(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/connections/pending", headers=auth_headers)
        assert response.status_code == 200

    async def test_self_connect_rejected(self, client: AsyncClient, auth_headers, test_user):
        response = await client.post(f"/api/v1/connections/request/{test_user.id}", headers=auth_headers)
        assert response.status_code == 422


@pytest.mark.asyncio
class TestExtendedProfile:
    """Extended profile endpoint tests."""

    async def test_list_publications(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/publications", headers=auth_headers)
        assert response.status_code == 200

    async def test_add_publication(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/profile/me/publications", headers=auth_headers, json={
            "publication_type": "blog_post",
            "title": "Test Blog Post",
        })
        assert response.status_code == 200

    async def test_list_awards(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/awards", headers=auth_headers)
        assert response.status_code == 200

    async def test_list_tools(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/tools", headers=auth_headers)
        assert response.status_code == 200

    async def test_add_tool(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/profile/me/tools", headers=auth_headers, json={
            "name": "VS Code",
            "category": "editor",
        })
        assert response.status_code == 200

    async def test_list_services(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/services", headers=auth_headers)
        assert response.status_code == 200

    async def test_contact_form(self, client: AsyncClient, test_user):
        response = await client.post(f"/api/v1/contact/{test_user.username}", json={
            "sender_name": "Jane Doe",
            "sender_email": "jane@example.com",
            "inquiry_type": "hiring",
            "subject": "Job opportunity",
            "message": "I'd love to discuss a role with you at our company...",
        })
        assert response.status_code == 200

    async def test_contact_form_too_short(self, client: AsyncClient, test_user):
        response = await client.post(f"/api/v1/contact/{test_user.username}", json={
            "sender_name": "Jane",
            "sender_email": "jane@example.com",
            "inquiry_type": "hiring",
            "subject": "Hi",
            "message": "Short",  # Less than 20 chars
        })
        assert response.status_code == 422


@pytest.mark.asyncio
class TestPortfolio:
    """Portfolio endpoint tests."""

    async def test_list_projects(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/portfolio", headers=auth_headers)
        assert response.status_code == 200

    async def test_add_project(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/profile/me/portfolio", headers=auth_headers, json={
            "title": "My Project",
            "description": "A test project",
            "project_type": "personal",
        })
        assert response.status_code == 200

    async def test_privacy_settings_get(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/privacy", headers=auth_headers)
        assert response.status_code == 200

    async def test_privacy_settings_update(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/profile/me/privacy", headers=auth_headers, json={
            "show_skill_scores": False,
        })
        assert response.status_code == 200
