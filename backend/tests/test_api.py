"""Tests for auth and profile endpoints."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestAuth:
    """Authentication endpoint tests."""

    async def test_register_success(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/register", json={
            "email": "new@pravya.com",
            "password": "SecurePass123!",
            "full_name": "New User",
            "username": "newuser",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]
        assert "refresh_token" in data["data"]

    async def test_register_duplicate_email(self, client: AsyncClient, test_user):
        response = await client.post("/api/v1/auth/register", json={
            "email": "test@pravya.com",
            "password": "SecurePass123!",
            "full_name": "Another User",
            "username": "another",
        })
        assert response.status_code == 409

    async def test_register_weak_password(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/register", json={
            "email": "weak@pravya.com",
            "password": "weak",
            "full_name": "Weak User",
            "username": "weakuser",
        })
        assert response.status_code == 422

    async def test_login_success(self, client: AsyncClient, test_user):
        response = await client.post("/api/v1/auth/login", json={
            "email": "test@pravya.com",
            "password": "TestPass123!",
        })
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert "access_token" in data["data"]

    async def test_login_wrong_password(self, client: AsyncClient, test_user):
        response = await client.post("/api/v1/auth/login", json={
            "email": "test@pravya.com",
            "password": "WrongPass123!",
        })
        assert response.status_code == 401

    async def test_refresh_token(self, client: AsyncClient, test_user):
        # Login first
        login_resp = await client.post("/api/v1/auth/login", json={
            "email": "test@pravya.com",
            "password": "TestPass123!",
        })
        refresh_token = login_resp.json()["data"]["refresh_token"]

        # Refresh
        response = await client.post("/api/v1/auth/refresh", json={
            "refresh_token": refresh_token,
        })
        assert response.status_code == 200
        assert "access_token" in response.json()["data"]


@pytest.mark.asyncio
class TestProfile:
    """Profile endpoint tests."""

    async def test_get_my_profile(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["data"]["username"] == "testuser"

    async def test_get_my_profile_unauthorized(self, client: AsyncClient):
        response = await client.get("/api/v1/profile/me")
        assert response.status_code == 401

    async def test_update_profile(self, client: AsyncClient, auth_headers):
        response = await client.put("/api/v1/profile/me", headers=auth_headers, json={
            "professional_title": "Senior Engineer",
            "bio": "Building cool things",
            "location": "Bengaluru, India",
        })
        assert response.status_code == 200

    async def test_get_public_profile(self, client: AsyncClient, test_user):
        response = await client.get(f"/api/v1/profile/{test_user.username}")
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["username"] == "testuser"

    async def test_get_public_profile_not_found(self, client: AsyncClient):
        response = await client.get("/api/v1/profile/nonexistent")
        assert response.status_code == 404


@pytest.mark.asyncio
class TestExperience:
    """Work experience endpoint tests."""

    async def test_add_experience(self, client: AsyncClient, auth_headers):
        response = await client.post("/api/v1/profile/me/experience", headers=auth_headers, json={
            "company_name": "Pravya",
            "job_title": "Senior Engineer",
            "start_date": "2023-01-01",
            "is_current": True,
        })
        assert response.status_code == 200
        assert response.json()["success"] is True

    async def test_list_experiences(self, client: AsyncClient, auth_headers):
        response = await client.get("/api/v1/profile/me/experience", headers=auth_headers)
        assert response.status_code == 200


@pytest.mark.asyncio
class TestHealthCheck:
    """System endpoint tests."""

    async def test_health(self, client: AsyncClient):
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"
