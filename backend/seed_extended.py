"""Extended seed data for demo user — populates all CV sections."""

import asyncio
from datetime import date, datetime, timezone
from decimal import Decimal

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select

from app.config import get_settings
from app.models.user import User
from app.models.extended_profile import (
    Publication, Award, Recommendation, GitHubStats, CodingPlatformProfile,
    DeveloperTool, SpokenLanguage, VolunteerWork, VideoIntroduction,
    ServiceOffering, CaseStudy, OpenSourceContribution, AvailabilitySchedule,
)

settings = get_settings()


async def seed_extended():
    engine = create_async_engine(settings.DATABASE_URL)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as db:
        # Get demo user
        result = await db.execute(select(User).where(User.username == "priyasharma"))
        user = result.scalar_one_or_none()
        if not user:
            print("Demo user not found. Run seed.py first.")
            return

        uid = user.id
        print(f"Seeding extended data for {user.full_name}...")

        # ─── Publications ─────────────────────────
        publications = [
            Publication(user_id=uid, publication_type="conference_talk", title="Scaling Skill Verification to 50K Assessments/Month",
                description="Deep dive into how Pravya processes and verifies 50,000+ skill assessments monthly using event-driven architecture, WebSocket-based proctoring, and blockchain anchoring.",
                publication_name="JSConf India 2024", published_date=date(2024, 11, 15),
                video_url="https://youtube.com/watch?v=example1", slides_url="https://speakerdeck.com/example1",
                tags=["architecture", "event-driven", "nodejs", "blockchain"], is_featured=True, sort_order=0),
            Publication(user_id=uid, publication_type="blog_post", title="Why We Migrated from REST to tRPC: A 6-Month Retrospective",
                description="Lessons learned from migrating Pravya's internal APIs from REST to tRPC, including type safety wins, DX improvements, and the trade-offs we encountered.",
                url="https://blog.pravya.com/rest-to-trpc", publication_name="Pravya Engineering Blog",
                published_date=date(2024, 8, 20), tags=["trpc", "typescript", "api-design", "dx"], view_count=12400, sort_order=1),
            Publication(user_id=uid, publication_type="article", title="Building a Real-time Collaborative Assessment Engine",
                description="Technical article on building Pravya's live coding assessment engine with WebSocket multiplexing, CRDT-based conflict resolution, and sub-100ms latency.",
                url="https://medium.com/@priyasharma/real-time-assessment", publication_name="Medium - Better Programming",
                published_date=date(2024, 5, 10), tags=["websocket", "crdt", "real-time"], view_count=8700, sort_order=2),
            Publication(user_id=uid, publication_type="podcast", title="The Future of Skill Verification in Tech",
                description="Interview on the Code Newbie podcast discussing blockchain-verified skills, the state of technical interviews, and building trust in professional credentials.",
                url="https://codenewbie.org/podcast/example", publication_name="CodeNewbie Podcast",
                published_date=date(2024, 3, 5), tags=["career", "verification", "interviews"], sort_order=3),
            Publication(user_id=uid, publication_type="workshop", title="FastAPI + SQLAlchemy Async Workshop",
                description="3-hour hands-on workshop at PyCon India covering async SQLAlchemy, dependency injection patterns, and production-ready FastAPI application architecture.",
                publication_name="PyCon India 2023", published_date=date(2023, 10, 1),
                slides_url="https://speakerdeck.com/example2", tags=["python", "fastapi", "sqlalchemy"], sort_order=4),
            Publication(user_id=uid, publication_type="video_tutorial", title="Building a Full-Stack App with Next.js 14 + FastAPI",
                description="Complete 4-part video series building a production app from scratch with Next.js App Router, FastAPI, PostgreSQL, and Docker.",
                url="https://youtube.com/playlist?list=example", published_date=date(2024, 1, 15),
                tags=["nextjs", "fastapi", "tutorial", "fullstack"], view_count=45000, sort_order=5),
        ]
        for p in publications:
            db.add(p)

        # ─── Awards ───────────────────────────────
        awards = [
            Award(user_id=uid, title="Winner — HackBangalore 2024", issuer="NASSCOM",
                category="hackathon", description="Built an AI-powered skill gap analyzer in 48 hours. Won among 200+ teams.",
                date_received=date(2024, 6, 15), is_featured=True),
            Award(user_id=uid, title="Google Developer Expert — Web Technologies", issuer="Google",
                category="industry", description="Recognized as a Google Developer Expert for contributions to the web development community.",
                date_received=date(2023, 9, 1), is_featured=True),
            Award(user_id=uid, title="Open Source Contributor of the Year", issuer="GirlScript Foundation",
                category="open_source", description="Recognized for sustained open-source contributions and mentoring 50+ new contributors.",
                date_received=date(2023, 12, 10)),
            Award(user_id=uid, title="30 Under 30 — Technology", issuer="Forbes India",
                category="industry", description="Featured in Forbes India's 30 Under 30 list for technology leaders.",
                date_received=date(2024, 1, 5), is_featured=True),
            Award(user_id=uid, title="Best Paper — Distributed Systems Track", issuer="ACM SIGCOMM",
                category="academic", description="Research paper on low-latency WebSocket multiplexing for collaborative applications.",
                date_received=date(2022, 8, 20)),
        ]
        for a in awards:
            db.add(a)

        # ─── Recommendations ─────────────────────
        recommendations = [
            Recommendation(user_id=uid, recommender_name="Rajesh Kumar", recommender_title="VP of Engineering",
                recommender_company="Flipkart", relationship_context="Managed Priya's team at Flipkart (2019-2022)",
                content="Priya is one of the most talented engineers I've had the pleasure of working with. She single-handedly redesigned our search ranking pipeline, improving relevance by 25%. Her ability to break down complex system design challenges into actionable plans is exceptional. She's also a wonderful mentor — three engineers on her pod were promoted under her guidance. Any company would be lucky to have her.",
                skills_highlighted=["System Design", "Technical Leadership", "Python", "Search Systems"],
                is_verified=True, is_featured=True),
            Recommendation(user_id=uid, recommender_name="Sarah Chen", recommender_title="Staff Engineer",
                recommender_company="Google", relationship_context="Co-presented at JSConf India 2024",
                content="I've collaborated with Priya on several conference talks and open-source projects. Her depth of knowledge in full-stack architecture is remarkable. She brings clarity to complex topics and has a rare ability to make senior-level concepts accessible. Her SkillVerify engine is genuinely innovative — I wish I had built it.",
                skills_highlighted=["Architecture", "TypeScript", "Public Speaking"],
                is_verified=True, is_featured=True),
            Recommendation(user_id=uid, recommender_name="Amit Patel", recommender_title="CTO",
                recommender_company="Pravya Technologies", relationship_context="Priya's current CTO at Pravya",
                content="Priya joined Pravya as our first platform engineer and has since built the entire skill verification infrastructure from the ground up. She architects systems that are elegant, scalable, and battle-tested. Her code reviews are educational — every PR she reviews becomes a learning opportunity for the team. She's the technical backbone of our platform.",
                skills_highlighted=["FastAPI", "PostgreSQL", "Architecture", "Code Review"],
                is_verified=True, is_featured=True),
        ]
        for r in recommendations:
            db.add(r)

        # ─── GitHub Stats ─────────────────────────
        github = GitHubStats(
            user_id=uid, github_username="priyasharma",
            public_repos=47, total_stars=5840, total_forks=890, followers=2340, following=180,
            total_contributions_last_year=1847, total_prs_merged=342, total_issues_opened=89,
            total_code_reviews=156, longest_streak_days=147, current_streak_days=23,
            top_languages={"TypeScript": 38, "Python": 32, "JavaScript": 12, "Go": 8, "Rust": 5, "CSS": 3, "Other": 2},
            pinned_repos=[
                {"name": "skillverify-engine", "description": "Blockchain-anchored skill verification system with cryptographic proofs", "stars": 2340, "forks": 340, "language": "TypeScript", "url": "https://github.com/priyasharma/skillverify"},
                {"name": "realtimeboard", "description": "Open-source collaborative whiteboard with CRDT sync", "stars": 1890, "forks": 280, "language": "TypeScript", "url": "https://github.com/priyasharma/realtimeboard"},
                {"name": "fastapi-production", "description": "Production-ready FastAPI boilerplate with async everything", "stars": 890, "forks": 190, "language": "Python", "url": "https://github.com/priyasharma/fastapi-production"},
                {"name": "ws-multiplexer", "description": "Sub-100ms WebSocket multiplexing library", "stars": 450, "forks": 67, "language": "Rust", "url": "https://github.com/priyasharma/ws-multiplexer"},
            ],
            contribution_calendar={f"2024-{m:02d}-{d:02d}": (d * m) % 15 for m in range(1, 13) for d in range(1, 29)},
            organizations=[{"name": "Pravya", "avatar_url": ""}, {"name": "GirlScript", "avatar_url": ""}, {"name": "OSS India", "avatar_url": ""}],
            last_synced_at=datetime.now(timezone.utc),
        )
        db.add(github)

        # ─── Coding Platforms ─────────────────────
        coding = [
            CodingPlatformProfile(user_id=uid, platform="leetcode", username="priya_sharma", profile_url="https://leetcode.com/priya_sharma",
                rating=2180, max_rating=2250, rank="Knight", problems_solved=487, contests_participated=42, global_ranking=12500),
            CodingPlatformProfile(user_id=uid, platform="hackerrank", username="priyasharma", profile_url="https://hackerrank.com/priyasharma",
                rating=2450, rank="6 Star", problems_solved=320, contests_participated=18),
            CodingPlatformProfile(user_id=uid, platform="codeforces", username="priya_s", profile_url="https://codeforces.com/profile/priya_s",
                rating=1650, max_rating=1720, rank="Expert", problems_solved=210, contests_participated=35),
        ]
        for c in coding:
            db.add(c)

        # ─── Developer Tools ─────────────────────
        tools = [
            DeveloperTool(user_id=uid, name="VS Code", category="editor", description="Primary editor with Vim keybindings", years_used=6, is_primary=True, sort_order=0),
            DeveloperTool(user_id=uid, name="Neovim", category="editor", description="For quick edits and SSH sessions", years_used=4, sort_order=1),
            DeveloperTool(user_id=uid, name="Warp", category="terminal", description="AI-powered terminal", years_used=2, is_primary=True, sort_order=2),
            DeveloperTool(user_id=uid, name="Docker Desktop", category="devops", years_used=5, is_primary=True, sort_order=3),
            DeveloperTool(user_id=uid, name="Figma", category="design", description="UI design and prototyping", years_used=3, sort_order=4),
            DeveloperTool(user_id=uid, name="Linear", category="productivity", description="Project management", years_used=2, sort_order=5),
            DeveloperTool(user_id=uid, name="Datadog", category="monitoring", description="APM and log management", years_used=3, sort_order=6),
            DeveloperTool(user_id=uid, name="GitHub Copilot", category="ai", description="AI pair programming", years_used=2, sort_order=7),
            DeveloperTool(user_id=uid, name="Claude", category="ai", description="Architecture decisions and code review", years_used=1, sort_order=8),
            DeveloperTool(user_id=uid, name="TablePlus", category="database_tool", description="PostgreSQL GUI", years_used=4, sort_order=9),
            DeveloperTool(user_id=uid, name="Postman", category="testing", years_used=5, sort_order=10),
            DeveloperTool(user_id=uid, name="Slack", category="communication", years_used=6, sort_order=11),
        ]
        for t in tools:
            db.add(t)

        # ─── Languages ───────────────────────────
        languages = [
            SpokenLanguage(user_id=uid, language="English", proficiency="fluent", sort_order=0),
            SpokenLanguage(user_id=uid, language="Hindi", proficiency="native", sort_order=1),
            SpokenLanguage(user_id=uid, language="Kannada", proficiency="intermediate", sort_order=2),
            SpokenLanguage(user_id=uid, language="Tamil", proficiency="basic", sort_order=3),
        ]
        for l in languages:
            db.add(l)

        # ─── Volunteer ───────────────────────────
        volunteer = [
            VolunteerWork(user_id=uid, organization="GirlScript Foundation", role="Lead Mentor",
                description="Mentoring 50+ aspiring developers through the Summer of Code program. Reviewing PRs, conducting workshops, and building open-source literacy.",
                start_date=date(2022, 5, 1), is_current=True),
            VolunteerWork(user_id=uid, organization="WomenWhoCode Bengaluru", role="Technical Speaker & Workshop Lead",
                description="Regular speaker at monthly meetups. Led 8 workshops on Python, FastAPI, and system design.",
                start_date=date(2021, 3, 1), is_current=True),
            VolunteerWork(user_id=uid, organization="Teach for India", role="CS Curriculum Volunteer",
                description="Designed and delivered a 12-week introductory computer science curriculum for underprivileged high school students.",
                start_date=date(2020, 6, 1), end_date=date(2021, 2, 28)),
        ]
        for v in volunteer:
            db.add(v)

        # ─── Services ────────────────────────────
        services = [
            ServiceOffering(user_id=uid, service_name="Architecture Review", description="Deep review of your system architecture with written report and recommendations. Covers scalability, security, performance, and cost optimization.",
                rate_amount=Decimal("250"), rate_currency="USD", rate_type="session", min_engagement_hours=2,
                avg_rating=Decimal("4.9"), total_sessions=34, response_time_hours=24, sort_order=0),
            ServiceOffering(user_id=uid, service_name="Technical Mock Interview", description="1-hour mock interview simulating FAANG-level system design and coding interviews. Detailed feedback report included.",
                rate_amount=Decimal("150"), rate_currency="USD", rate_type="session",
                avg_rating=Decimal("4.8"), total_sessions=89, response_time_hours=12, sort_order=1),
            ServiceOffering(user_id=uid, service_name="Code Review & Mentoring", description="In-depth code review of your project with actionable feedback on architecture, patterns, testing, and best practices.",
                rate_amount=Decimal("120"), rate_currency="USD", rate_type="hourly",
                avg_rating=Decimal("5.0"), total_sessions=52, response_time_hours=48, sort_order=2),
            ServiceOffering(user_id=uid, service_name="Consulting & Advisory", description="Technical consulting for startups. Stack selection, architecture design, team scaling, and technical due diligence.",
                rate_amount=Decimal("300"), rate_currency="USD", rate_type="hourly", min_engagement_hours=5,
                avg_rating=Decimal("4.9"), total_sessions=18, response_time_hours=24, sort_order=3),
        ]
        for s in services:
            db.add(s)

        # ─── Case Studies ────────────────────────
        case_studies = [
            CaseStudy(user_id=uid, title="Scaling Pravya's Skill Verification Pipeline", slug="pravya-skill-verification",
                subtitle="From 100 to 50,000 assessments per month in 6 months",
                client_name="Pravya Technologies (Internal)", is_featured=True,
                challenge="Pravya's initial assessment system was a monolithic Django app processing 100 assessments/day. As we onboarded enterprise clients, we needed to scale to 50K/month with sub-second verification, real-time proctoring, and blockchain proof generation — while maintaining 99.9% uptime.",
                approach="Decomposed the monolith into event-driven microservices. Built a WebSocket multiplexer for real-time proctoring. Implemented CQRS for assessment reads/writes. Designed a blockchain anchoring system using Polygon for cryptographic proof generation.",
                solution="Architecture: FastAPI microservices → RabbitMQ event bus → PostgreSQL (write) + Redis (read) → Polygon smart contract. Real-time: Custom WebSocket multiplexer with sub-100ms latency. Proctoring: Browser fingerprinting + tab-switch detection + AI-powered anomaly detection.",
                results="Scaled from 100 to 50,000+ assessments/month. Reduced verification time from 48 hours to 2 seconds. Achieved 99.95% uptime. Reduced infrastructure costs by 40% through event-driven architecture. Onboarded 12 enterprise clients.",
                technologies_used=["FastAPI", "PostgreSQL", "Redis", "RabbitMQ", "WebSocket", "Polygon", "Docker", "Kubernetes", "Terraform"],
                metrics=[{"label": "Assessments/month", "value": "50K+"}, {"label": "Verification time", "value": "< 2s"}, {"label": "Uptime", "value": "99.95%"}, {"label": "Cost reduction", "value": "40%"}],
                timeline_weeks=24, team_size=5, role_description="Lead Architect & primary IC. Designed the overall architecture, built the WebSocket multiplexer, implemented the blockchain anchoring layer, and led the team through the migration.",
                sort_order=0),
            CaseStudy(user_id=uid, title="Real-time Collaborative Whiteboard", slug="realtimeboard",
                subtitle="Open-source Miro alternative with CRDT-based real-time sync",
                is_featured=True,
                challenge="Building a real-time collaborative whiteboard that could support 50+ concurrent users on a single board with zero conflicts, offline support, and infinite canvas — all as an open-source project with zero infrastructure budget.",
                approach="Used CRDTs (Conflict-free Replicated Data Types) for conflict resolution instead of OT. Built custom Y.js document types for whiteboard primitives. WebSocket server with room-based multiplexing. Canvas rendering with WebGL for performance.",
                solution="TypeScript monorepo: @realtimeboard/core (CRDT engine), @realtimeboard/web (React + WebGL canvas), @realtimeboard/server (WebSocket rooms). Deployed on Cloudflare Workers for edge-first latency.",
                results="2,300+ GitHub stars. 5,000+ monthly users. Featured in JavaScript Weekly and Hacker News front page. Sub-50ms sync latency across continents. Used by 3 companies in production.",
                technologies_used=["TypeScript", "React", "WebGL", "Y.js", "WebSocket", "Cloudflare Workers"],
                metrics=[{"label": "GitHub Stars", "value": "2.3K"}, {"label": "Monthly Users", "value": "5K+"}, {"label": "Sync Latency", "value": "< 50ms"}],
                timeline_weeks=16, team_size=1, role_description="Solo creator and maintainer. Designed the CRDT-based sync engine, built the WebGL canvas renderer, and grew the open-source community.",
                live_url="https://realtimeboard.dev", github_url="https://github.com/priyasharma/realtimeboard",
                sort_order=1),
        ]
        for cs in case_studies:
            db.add(cs)

        # ─── OSS Contributions ───────────────────
        oss = [
            OpenSourceContribution(user_id=uid, repo_name="fastapi", repo_owner="tiangolo", repo_url="https://github.com/tiangolo/fastapi",
                contribution_type="contributor", description="Fixed async session handling in dependency injection. Added WebSocket authentication middleware.",
                prs_merged=8, issues_resolved=5, repo_stars=75000, role="Top Contributor", is_featured=True),
            OpenSourceContribution(user_id=uid, repo_name="sqlalchemy", repo_owner="sqlalchemy", repo_url="https://github.com/sqlalchemy/sqlalchemy",
                contribution_type="contributor", description="Improved async session performance in bulk operations. Documentation improvements for async patterns.",
                prs_merged=4, issues_resolved=3, repo_stars=9000),
            OpenSourceContribution(user_id=uid, repo_name="yjs", repo_owner="yjs", repo_url="https://github.com/yjs/yjs",
                contribution_type="contributor", description="Added custom document types for spatial data. Performance optimizations for large documents.",
                prs_merged=6, issues_resolved=2, repo_stars=15000, role="Contributor"),
        ]
        for o in oss:
            db.add(o)

        # ─── Availability ────────────────────────
        availability = AvailabilitySchedule(
            user_id=uid, timezone="Asia/Kolkata",
            available_hours_json={"mon": [{"start": "10:00", "end": "18:00"}], "tue": [{"start": "10:00", "end": "18:00"}], "wed": [{"start": "10:00", "end": "18:00"}], "thu": [{"start": "10:00", "end": "18:00"}], "fri": [{"start": "10:00", "end": "16:00"}]},
            next_available_date=date(2025, 4, 1),
            booking_url="https://cal.com/priyasharma",
            max_hours_per_week=10,
            is_accepting_clients=True,
            preferred_contact_method="calendly",
            intro_message="I'm available for architecture reviews, technical consulting, mock interviews, and mentoring. I typically respond within 24 hours. For ongoing engagements, let's start with a 30-minute discovery call.",
        )
        db.add(availability)

        # ─── Video Introduction ──────────────────
        video = VideoIntroduction(
            user_id=uid,
            video_url="https://www.youtube.com/embed/dQw4w9WgXcQ",
            thumbnail_url="https://images.unsplash.com/photo-1573497019940-1c28c88b4f3e?w=800",
            duration_seconds=90,
            transcript="Hi, I'm Priya Sharma. I'm a senior full-stack engineer...",
        )
        db.add(video)

        await db.commit()
        print("Extended seed data complete!")
        print("  Added: 6 publications, 5 awards, 3 recommendations, GitHub stats,")
        print("         3 coding platforms, 12 tools, 4 languages, 3 volunteer roles,")
        print("         4 services, 2 case studies, 3 OSS contributions, availability, video")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_extended())
