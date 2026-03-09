"""Seed data for development and testing."""

import asyncio
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.config import get_settings
from app.models import *
from app.utils.security import hash_password

settings = get_settings()

SKILLS_CATALOG = [
    # Languages
    ("Python", "python", "language"),
    ("JavaScript", "javascript", "language"),
    ("TypeScript", "typescript", "language"),
    ("Java", "java", "language"),
    ("Go", "go", "language"),
    ("Rust", "rust", "language"),
    ("C++", "cpp", "language"),
    ("Ruby", "ruby", "language"),
    ("Kotlin", "kotlin", "language"),
    ("Swift", "swift", "language"),
    ("PHP", "php", "language"),
    ("C#", "csharp", "language"),
    ("Scala", "scala", "language"),
    # Frameworks
    ("React", "react", "framework"),
    ("Next.js", "nextjs", "framework"),
    ("Vue.js", "vuejs", "framework"),
    ("Angular", "angular", "framework"),
    ("Django", "django", "framework"),
    ("FastAPI", "fastapi", "framework"),
    ("Flask", "flask", "framework"),
    ("Spring Boot", "spring-boot", "framework"),
    ("Express.js", "expressjs", "framework"),
    ("NestJS", "nestjs", "framework"),
    ("Ruby on Rails", "rails", "framework"),
    ("Laravel", "laravel", "framework"),
    ("Svelte", "svelte", "framework"),
    # Databases
    ("PostgreSQL", "postgresql", "database"),
    ("MySQL", "mysql", "database"),
    ("MongoDB", "mongodb", "database"),
    ("Redis", "redis", "database"),
    ("Elasticsearch", "elasticsearch", "database"),
    ("DynamoDB", "dynamodb", "database"),
    ("Neo4j", "neo4j", "database"),
    ("Cassandra", "cassandra", "database"),
    # Cloud
    ("AWS", "aws", "cloud"),
    ("Google Cloud", "gcp", "cloud"),
    ("Azure", "azure", "cloud"),
    ("Terraform", "terraform", "cloud"),
    ("Cloudflare", "cloudflare", "cloud"),
    # DevOps
    ("Docker", "docker", "devops"),
    ("Kubernetes", "kubernetes", "devops"),
    ("CI/CD", "cicd", "devops"),
    ("GitHub Actions", "github-actions", "devops"),
    ("Jenkins", "jenkins", "devops"),
    ("Prometheus", "prometheus", "devops"),
    ("Grafana", "grafana", "devops"),
    ("Ansible", "ansible", "devops"),
    # Testing
    ("Unit Testing", "unit-testing", "testing"),
    ("Integration Testing", "integration-testing", "testing"),
    ("E2E Testing", "e2e-testing", "testing"),
    ("Load Testing", "load-testing", "testing"),
    ("Security Testing", "security-testing", "testing"),
    # System Design
    ("System Design", "system-design", "system_design"),
    ("Microservices", "microservices", "system_design"),
    ("Event-Driven Architecture", "event-driven", "system_design"),
    ("API Design", "api-design", "system_design"),
    ("Data Modeling", "data-modeling", "system_design"),
    # Soft Skills
    ("Technical Leadership", "tech-leadership", "soft_skill"),
    ("Code Review", "code-review-skill", "soft_skill"),
    ("Mentoring", "mentoring", "soft_skill"),
    ("Communication", "communication", "soft_skill"),
    ("Agile / Scrum", "agile-scrum", "soft_skill"),
]


async def seed_database():
    """Populate the database with initial seed data."""
    engine = create_async_engine(settings.DATABASE_URL)
    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with session_factory() as db:
        # ─── Seed Skills ─────────────────────────
        print("Seeding skills catalog...")
        skill_map = {}
        for name, slug, category in SKILLS_CATALOG:
            skill = Skill(name=name, slug=slug, category=category)
            db.add(skill)
            await db.flush()
            skill_map[slug] = skill.id
        print(f"  Created {len(SKILLS_CATALOG)} skills")

        # ─── Seed Demo User ──────────────────────
        print("Seeding demo user...")
        demo_user = User(
            email="demo@pravya.com",
            password_hash=hash_password("DemoPass123!"),
            full_name="Priya Sharma",
            username="priyasharma",
            professional_title="Senior Full-Stack Engineer",
            current_company="Pravya Technologies",
            location="Bengaluru, India",
            remote_preference="hybrid",
            bio="Passionate full-stack engineer with 8+ years building scalable web platforms. "
                "Open-source contributor. Speaker at JSConf India. Currently leading the platform "
                "team at Pravya, building the future of verified professional networking.",
            pronouns="she/her",
            is_verified=True,
            is_open_to_collab=True,
            email_verified=True,
            profile_completeness=92,
        )
        db.add(demo_user)
        await db.flush()

        # ─── Demo User Skills ────────────────────
        demo_skills = [
            ("python", 8.7, "advanced", 12, "improving", True),
            ("typescript", 9.2, "expert", 5, "improving", True),
            ("react", 9.0, "expert", 8, "stable", True),
            ("nextjs", 8.5, "advanced", 10, "improving", True),
            ("fastapi", 8.8, "advanced", 7, "improving", True),
            ("postgresql", 8.1, "advanced", 15, "stable", True),
            ("aws", 7.5, "competent", 20, "improving", False),
            ("docker", 7.8, "competent", 18, "stable", True),
            ("kubernetes", 6.5, "competent", 30, "improving", False),
            ("system-design", 8.3, "advanced", 11, "stable", True),
            ("redis", 7.2, "competent", 22, "stable", False),
            ("graphana", 6.0, "developing", 40, "improving", False),
        ]
        for slug, score, level, pctile, trend, verified in demo_skills:
            sid = skill_map.get(slug)
            if not sid:
                continue
            us = UserSkill(
                user_id=demo_user.id, skill_id=sid,
                score=Decimal(str(score)), level=level,
                percentile_rank=pctile, trend=trend,
                is_verified=verified, peer_endorsement_count=15 - pctile // 5,
                last_assessed_at=datetime.now(timezone.utc) - timedelta(days=pctile),
            )
            db.add(us)

        # ─── Demo Work Experiences ───────────────
        experiences = [
            {
                "company_name": "Pravya Technologies",
                "job_title": "Senior Full-Stack Engineer",
                "employment_type": "full_time",
                "location": "Bengaluru, India",
                "is_remote": False,
                "start_date": date(2022, 3, 1),
                "is_current": True,
                "description": "Leading the platform team building Pravya's core user profile and skill verification systems.",
                "achievements": [
                    {"description": "Reduced API response times by 60% through Redis caching and query optimization", "metric": "Performance", "value": "60% faster"},
                    {"description": "Designed and implemented the skill verification pipeline processing 10K+ assessments/month"},
                    {"description": "Led migration from monolith to microservices, improving deploy frequency by 4x"},
                ],
                "team_size": 8,
                "sort_order": 0,
            },
            {
                "company_name": "Flipkart",
                "job_title": "Software Engineer II",
                "employment_type": "full_time",
                "location": "Bengaluru, India",
                "start_date": date(2019, 6, 1),
                "end_date": date(2022, 2, 28),
                "description": "Worked on the product catalog and search infrastructure serving 200M+ users.",
                "achievements": [
                    {"description": "Built real-time inventory sync system handling 50K events/second"},
                    {"description": "Improved search relevance by 25% through ML-based ranking"},
                ],
                "team_size": 12,
                "sort_order": 1,
            },
            {
                "company_name": "ThoughtWorks",
                "job_title": "Graduate Consultant",
                "employment_type": "full_time",
                "location": "Pune, India",
                "start_date": date(2017, 7, 1),
                "end_date": date(2019, 5, 31),
                "description": "Consulted for enterprise clients on digital transformation and agile delivery.",
                "sort_order": 2,
            },
        ]
        for exp_data in experiences:
            exp = WorkExperience(user_id=demo_user.id, **exp_data)
            db.add(exp)

        # ─── Demo Education ──────────────────────
        edu = Education(
            user_id=demo_user.id,
            institution_name="Indian Institute of Technology, Delhi",
            degree="B.Tech",
            field_of_study="Computer Science and Engineering",
            gpa=Decimal("8.9"),
            show_gpa=True,
            start_date=date(2013, 8, 1),
            end_date=date(2017, 5, 31),
        )
        db.add(edu)

        # ─── Demo Certifications ─────────────────
        certs = [
            Certification(user_id=demo_user.id, name="AWS Solutions Architect – Associate", issuing_organization="Amazon Web Services", issue_date=date(2023, 6, 15), is_verified=True),
            Certification(user_id=demo_user.id, name="Google Cloud Professional Data Engineer", issuing_organization="Google Cloud", issue_date=date(2023, 1, 10)),
            Certification(user_id=demo_user.id, name="CKA: Certified Kubernetes Administrator", issuing_organization="CNCF", issue_date=date(2022, 11, 20), is_verified=True),
        ]
        for cert in certs:
            db.add(cert)

        # ─── Demo Portfolio Projects ─────────────
        projects = [
            PortfolioProject(
                user_id=demo_user.id, title="SkillVerify Engine",
                description="Blockchain-anchored skill verification engine. Processes assessments, generates cryptographic proofs, and stores verification hashes on Polygon.",
                project_type="professional", is_featured=True, sort_order=0,
                github_url="https://github.com/priyasharma/skillverify",
                impact_metrics=[{"label": "Assessments processed", "value": "50K+"}, {"label": "Verification time", "value": "< 2s"}],
            ),
            PortfolioProject(
                user_id=demo_user.id, title="RealtimeBoard",
                description="Open-source collaborative whiteboard with WebSocket-based real-time sync, CRDT conflict resolution, and infinite canvas.",
                project_type="open_source", is_featured=True, sort_order=1,
                github_url="https://github.com/priyasharma/realtimeboard",
                live_url="https://realtimeboard.dev",
                impact_metrics=[{"label": "GitHub Stars", "value": "2.3K"}, {"label": "Monthly users", "value": "5K+"}],
            ),
            PortfolioProject(
                user_id=demo_user.id, title="FastAPI Boilerplate",
                description="Production-ready FastAPI boilerplate with async SQLAlchemy, JWT auth, Redis caching, Celery tasks, Docker, and Terraform.",
                project_type="open_source", sort_order=2,
                github_url="https://github.com/priyasharma/fastapi-boilerplate",
            ),
        ]
        for project in projects:
            db.add(project)

        # ─── Demo Privacy Settings ───────────────
        privacy = ProfilePrivacySettings(user_id=demo_user.id)
        db.add(privacy)

        # ─── Demo Activity ───────────────────────
        activities = [
            ActivityLog(user_id=demo_user.id, activity_type="assessment_taken", title="Scored 9.2 on TypeScript Assessment", description="Expert level achieved"),
            ActivityLog(user_id=demo_user.id, activity_type="badge_earned", title="Earned 'TypeScript Expert' badge"),
            ActivityLog(user_id=demo_user.id, activity_type="review_given", title="Completed peer review for React assessment"),
            ActivityLog(user_id=demo_user.id, activity_type="project_added", title="Added SkillVerify Engine to portfolio"),
            ActivityLog(user_id=demo_user.id, activity_type="endorsement_received", title="Received endorsement for Python from Rajesh K."),
            ActivityLog(user_id=demo_user.id, activity_type="skill_updated", title="FastAPI skill score improved to 8.8"),
            ActivityLog(user_id=demo_user.id, activity_type="certification_added", title="Added AWS Solutions Architect certification"),
        ]
        for act in activities:
            db.add(act)

        # ─── Second Demo User ────────────────────
        demo_user2 = User(
            email="alex@pravya.com",
            password_hash=hash_password("DemoPass123!"),
            full_name="Alex Chen",
            username="alexchen",
            professional_title="Staff Engineer",
            current_company="Google",
            location="Mountain View, CA",
            remote_preference="hybrid",
            bio="Staff engineer at Google working on distributed systems. Passionate about open source and mentoring.",
            is_verified=True,
            is_open_to_work=False,
            is_hiring=True,
            email_verified=True,
            profile_completeness=85,
        )
        db.add(demo_user2)
        await db.flush()

        privacy2 = ProfilePrivacySettings(user_id=demo_user2.id)
        db.add(privacy2)

        await db.commit()
        print("Seed data complete!")
        print(f"  Demo login: demo@pravya.com / DemoPass123!")
        print(f"  Demo login: alex@pravya.com / DemoPass123!")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_database())
