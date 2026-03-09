"""GitHub data import service — scan repos, detect skills, import contributions, stats."""

import asyncio
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity import OAuthAccount, OAuthProvider
from app.models.extended_profile import GitHubStats
from app.models.skill import Skill, UserSkill
from app.models.user import User

# Language → Skill slug mapping
LANG_TO_SKILL = {
    "Python": "python", "JavaScript": "javascript", "TypeScript": "typescript",
    "Java": "java", "Go": "go", "Rust": "rust", "C++": "cpp", "Ruby": "ruby",
    "Kotlin": "kotlin", "Swift": "swift", "PHP": "php", "C#": "csharp", "Scala": "scala",
}

# File patterns → Framework/tool skill slug
FRAMEWORK_PATTERNS = {
    "package.json": {"react": "react", "next": "nextjs", "vue": "vuejs", "angular": "angular", "svelte": "svelte", "express": "expressjs", "nestjs": "nestjs"},
    "requirements.txt": {"django": "django", "fastapi": "fastapi", "flask": "flask"},
    "Pipfile": {"django": "django", "fastapi": "fastapi", "flask": "flask"},
    "build.gradle": {"spring": "spring-boot"},
    "pom.xml": {"spring": "spring-boot"},
    "Gemfile": {"rails": "rails"},
    "Dockerfile": {"docker": "docker"},
    "docker-compose": {"docker": "docker"},
    "terraform": {"terraform": "terraform"},
    ".github/workflows": {"github-actions": "github-actions"},
    "Jenkinsfile": {"jenkins": "jenkins"},
    "kubernetes": {"kubernetes": "kubernetes"},
    ".k8s": {"kubernetes": "kubernetes"},
}

DB_PATTERNS = {
    "postgres": "postgresql", "mysql": "mysql", "mongodb": "mongodb",
    "redis": "redis", "elasticsearch": "elasticsearch", "dynamodb": "dynamodb",
}


class GitHubImportService:
    """Imports GitHub profile data, repos, languages, and detects skills."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def import_full_profile(self, user_id: UUID) -> dict:
        """Run the complete GitHub import pipeline for a user."""
        # Get GitHub access token
        oauth_result = await self.db.execute(
            select(OAuthAccount).where(
                OAuthAccount.user_id == user_id,
                OAuthAccount.provider == OAuthProvider.GITHUB,
            )
        )
        oauth = oauth_result.scalar_one_or_none()
        if not oauth or not oauth.access_token:
            return {"error": "No GitHub account linked"}

        token = oauth.access_token
        gh_data = oauth.profile_data or {}
        gh_username = gh_data.get("login", "")

        headers = {"Authorization": f"Bearer {token}", "Accept": "application/json"}

        async with httpx.AsyncClient(timeout=20.0) as client:
            # 1. Fetch user profile (fresh)
            user_resp = await client.get("https://api.github.com/user", headers=headers)
            if user_resp.status_code != 200:
                return {"error": "Failed to fetch GitHub profile"}
            gh_user = user_resp.json()

            # 2. Fetch all repos
            repos = await self._fetch_all_pages(client, f"https://api.github.com/user/repos?per_page=100&sort=updated", headers)

            # 3. Fetch organizations
            orgs_resp = await client.get(f"https://api.github.com/user/orgs", headers=headers)
            orgs = orgs_resp.json() if orgs_resp.status_code == 200 else []

            # 4. Fetch contribution stats (events-based approximation)
            events_resp = await client.get(f"https://api.github.com/users/{gh_username}/events?per_page=100", headers=headers)
            events = events_resp.json() if events_resp.status_code == 200 else []

        # 5. Analyze repos
        total_stars = sum(r.get("stargazers_count", 0) for r in repos)
        total_forks = sum(r.get("forks_count", 0) for r in repos)
        public_repos = len([r for r in repos if not r.get("private")])

        # Language breakdown
        lang_bytes = {}
        for repo in repos:
            lang = repo.get("language")
            if lang:
                size = repo.get("size", 0)
                lang_bytes[lang] = lang_bytes.get(lang, 0) + size
        total_bytes = sum(lang_bytes.values()) or 1
        top_languages = {lang: round(bytes_count / total_bytes * 100, 1) for lang, bytes_count in sorted(lang_bytes.items(), key=lambda x: -x[1])[:8]}

        # Pinned/top repos (top 6 by stars)
        top_repos = sorted(repos, key=lambda r: r.get("stargazers_count", 0), reverse=True)[:6]
        pinned_repos = [
            {
                "name": r["name"],
                "description": (r.get("description") or "")[:200],
                "stars": r.get("stargazers_count", 0),
                "forks": r.get("forks_count", 0),
                "language": r.get("language", ""),
                "url": r.get("html_url", ""),
            }
            for r in top_repos
        ]

        # PR and issue counts (from events approximation)
        pr_events = [e for e in events if e.get("type") == "PullRequestEvent"]
        issue_events = [e for e in events if e.get("type") == "IssuesEvent"]
        review_events = [e for e in events if e.get("type") == "PullRequestReviewEvent"]

        org_data = [{"name": o.get("login", ""), "avatar_url": o.get("avatar_url", "")} for o in orgs[:10]]

        # 6. Detect skills from repos
        detected_skills = set()

        # From languages
        for lang in top_languages.keys():
            skill_slug = LANG_TO_SKILL.get(lang)
            if skill_slug:
                detected_skills.add(skill_slug)

        # From repo names/descriptions/topics
        for repo in repos:
            name_lower = (repo.get("name", "") + " " + (repo.get("description") or "")).lower()
            topics = repo.get("topics", []) or []

            for pattern_file, framework_map in FRAMEWORK_PATTERNS.items():
                for keyword, slug in framework_map.items():
                    if keyword in name_lower or keyword in " ".join(topics):
                        detected_skills.add(slug)

            for keyword, slug in DB_PATTERNS.items():
                if keyword in name_lower or keyword in " ".join(topics):
                    detected_skills.add(slug)

        # 7. Save to GitHubStats
        existing = await self.db.execute(select(GitHubStats).where(GitHubStats.user_id == user_id))
        stats = existing.scalar_one_or_none()
        if not stats:
            stats = GitHubStats(user_id=user_id)
            self.db.add(stats)

        stats.github_username = gh_username
        stats.public_repos = public_repos
        stats.total_stars = total_stars
        stats.total_forks = total_forks
        stats.followers = gh_user.get("followers", 0)
        stats.following = gh_user.get("following", 0)
        stats.total_contributions_last_year = len(events)  # Approximation from events API
        stats.total_prs_merged = len(pr_events)
        stats.total_issues_opened = len(issue_events)
        stats.total_code_reviews = len(review_events)
        stats.top_languages = top_languages
        stats.pinned_repos = pinned_repos
        stats.organizations = org_data
        stats.last_synced_at = datetime.now(timezone.utc)

        # 8. Auto-add detected skills to user profile
        skill_names_added = []
        for slug in detected_skills:
            skill_result = await self.db.execute(select(Skill).where(Skill.slug == slug))
            skill = skill_result.scalar_one_or_none()
            if not skill:
                continue

            existing_us = await self.db.execute(
                select(UserSkill).where(UserSkill.user_id == user_id, UserSkill.skill_id == skill.id)
            )
            if not existing_us.scalar_one_or_none():
                self.db.add(UserSkill(user_id=user_id, skill_id=skill.id))
                skill_names_added.append(skill.name)

        await self.db.flush()

        return {
            "github_username": gh_username,
            "repos_scanned": len(repos),
            "total_stars": total_stars,
            "languages_detected": list(top_languages.keys()),
            "skills_auto_added": skill_names_added,
            "pinned_repos": len(pinned_repos),
            "organizations": len(org_data),
        }

    async def _fetch_all_pages(self, client: httpx.AsyncClient, url: str, headers: dict, max_pages: int = 5) -> list:
        """Fetch all pages of a paginated GitHub API endpoint."""
        all_items = []
        for page in range(1, max_pages + 1):
            separator = "&" if "?" in url else "?"
            resp = await client.get(f"{url}{separator}page={page}", headers=headers)
            if resp.status_code != 200:
                break
            items = resp.json()
            if not items:
                break
            all_items.extend(items)
            if len(items) < 100:
                break
        return all_items

    async def sync_github_stats(self, user_id: UUID) -> dict:
        """Re-sync GitHub stats (called periodically or on demand)."""
        return await self.import_full_profile(user_id)
