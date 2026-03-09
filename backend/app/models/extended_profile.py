"""Extended profile models — Publications, Awards, Recommendations, GitHub, Coding Platforms, Tools, Languages, Volunteer, Video, Rate Card, Case Studies."""

import enum
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, Date, DateTime, Enum, ForeignKey, Integer, Numeric,
    String, Text, func,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# ─── Publications & Speaking ─────────────────────
class PublicationType(str, enum.Enum):
    BLOG_POST = "blog_post"
    ARTICLE = "article"
    CONFERENCE_TALK = "conference_talk"
    WORKSHOP = "workshop"
    PODCAST = "podcast"
    VIDEO_TUTORIAL = "video_tutorial"
    BOOK = "book"
    BOOK_CHAPTER = "book_chapter"
    RESEARCH_PAPER = "research_paper"
    NEWSLETTER = "newsletter"
    OPEN_SOURCE_DOCS = "open_source_docs"


class Publication(Base):
    __tablename__ = "publications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    publication_type: Mapped[PublicationType] = mapped_column(Enum(PublicationType))
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str | None] = mapped_column(String(1000))
    publication_name: Mapped[str | None] = mapped_column(String(255))  # e.g., "Medium", "JSConf India", "O'Reilly"
    cover_image_url: Mapped[str | None] = mapped_column(String(500))
    slides_url: Mapped[str | None] = mapped_column(String(500))
    video_url: Mapped[str | None] = mapped_column(String(500))
    published_date: Mapped[date | None] = mapped_column(Date)
    co_authors: Mapped[list | None] = mapped_column(JSONB)  # [{name, url}]
    tags: Mapped[list | None] = mapped_column(JSONB)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="publications")


# ─── Awards & Achievements ──────────────────────
class AwardCategory(str, enum.Enum):
    HACKATHON = "hackathon"
    COMPETITION = "competition"
    COMMUNITY = "community"
    COMPANY = "company"
    ACADEMIC = "academic"
    OPEN_SOURCE = "open_source"
    INDUSTRY = "industry"
    PERSONAL = "personal"


class Award(Base):
    __tablename__ = "awards"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    issuer: Mapped[str | None] = mapped_column(String(255))
    category: Mapped[AwardCategory] = mapped_column(Enum(AwardCategory))
    description: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str | None] = mapped_column(String(500))
    image_url: Mapped[str | None] = mapped_column(String(500))
    date_received: Mapped[date | None] = mapped_column(Date)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="awards")


# ─── Recommendations / Testimonials ─────────────
class Recommendation(Base):
    __tablename__ = "recommendations"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    recommender_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    recommender_name: Mapped[str] = mapped_column(String(255), nullable=False)
    recommender_title: Mapped[str | None] = mapped_column(String(255))
    recommender_company: Mapped[str | None] = mapped_column(String(255))
    recommender_photo_url: Mapped[str | None] = mapped_column(String(500))
    recommender_linkedin_url: Mapped[str | None] = mapped_column(String(500))
    relationship_context: Mapped[str | None] = mapped_column(String(255))  # e.g., "Managed Priya at Flipkart"
    content: Mapped[str] = mapped_column(Text, nullable=False)
    skills_highlighted: Mapped[list | None] = mapped_column(JSONB)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", foreign_keys=[user_id], backref="recommendations_received")
    recommender = relationship("User", foreign_keys=[recommender_id])


# ─── GitHub Integration ─────────────────────────
class GitHubStats(Base):
    __tablename__ = "github_stats"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    github_username: Mapped[str] = mapped_column(String(100))
    public_repos: Mapped[int] = mapped_column(Integer, default=0)
    total_stars: Mapped[int] = mapped_column(Integer, default=0)
    total_forks: Mapped[int] = mapped_column(Integer, default=0)
    followers: Mapped[int] = mapped_column(Integer, default=0)
    following: Mapped[int] = mapped_column(Integer, default=0)
    total_contributions_last_year: Mapped[int] = mapped_column(Integer, default=0)
    total_prs_merged: Mapped[int] = mapped_column(Integer, default=0)
    total_issues_opened: Mapped[int] = mapped_column(Integer, default=0)
    total_code_reviews: Mapped[int] = mapped_column(Integer, default=0)
    longest_streak_days: Mapped[int] = mapped_column(Integer, default=0)
    current_streak_days: Mapped[int] = mapped_column(Integer, default=0)
    top_languages: Mapped[dict | None] = mapped_column(JSONB)  # {lang: percentage}
    pinned_repos: Mapped[list | None] = mapped_column(JSONB)  # [{name, description, stars, forks, language, url}]
    contribution_calendar: Mapped[dict | None] = mapped_column(JSONB)  # {date: count}
    organizations: Mapped[list | None] = mapped_column(JSONB)  # [{name, avatar_url}]
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", backref="github_stats")


# ─── Coding Platform Stats ──────────────────────
class CodingPlatform(str, enum.Enum):
    LEETCODE = "leetcode"
    HACKERRANK = "hackerrank"
    CODEFORCES = "codeforces"
    CODECHEF = "codechef"
    TOPCODER = "topcoder"
    KAGGLE = "kaggle"
    EXERCISM = "exercism"
    ADVENT_OF_CODE = "advent_of_code"


class CodingPlatformProfile(Base):
    __tablename__ = "coding_platform_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    platform: Mapped[CodingPlatform] = mapped_column(Enum(CodingPlatform))
    username: Mapped[str] = mapped_column(String(255))
    profile_url: Mapped[str | None] = mapped_column(String(500))
    rating: Mapped[int | None] = mapped_column(Integer)
    max_rating: Mapped[int | None] = mapped_column(Integer)
    rank: Mapped[str | None] = mapped_column(String(100))  # e.g., "Knight", "6 star"
    problems_solved: Mapped[int] = mapped_column(Integer, default=0)
    contests_participated: Mapped[int] = mapped_column(Integer, default=0)
    global_ranking: Mapped[int | None] = mapped_column(Integer)
    badges: Mapped[list | None] = mapped_column(JSONB)
    stats_json: Mapped[dict | None] = mapped_column(JSONB)  # Platform-specific stats
    last_synced_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="coding_platforms")


# ─── Developer Tools & Stack ─────────────────────
class ToolCategory(str, enum.Enum):
    EDITOR = "editor"
    TERMINAL = "terminal"
    BROWSER = "browser"
    DESIGN = "design"
    PRODUCTIVITY = "productivity"
    COMMUNICATION = "communication"
    DEVOPS = "devops"
    TESTING = "testing"
    DATABASE_TOOL = "database_tool"
    MONITORING = "monitoring"
    AI = "ai"
    OTHER = "other"


class DeveloperTool(Base):
    __tablename__ = "developer_tools"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[ToolCategory] = mapped_column(Enum(ToolCategory))
    icon_url: Mapped[str | None] = mapped_column(String(500))
    url: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(String(500))  # "Why I use it"
    years_used: Mapped[int | None] = mapped_column(Integer)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="developer_tools")


# ─── Human Languages ────────────────────────────
class LanguageProficiency(str, enum.Enum):
    NATIVE = "native"
    FLUENT = "fluent"
    ADVANCED = "advanced"
    INTERMEDIATE = "intermediate"
    BASIC = "basic"


class SpokenLanguage(Base):
    __tablename__ = "spoken_languages"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    language: Mapped[str] = mapped_column(String(100), nullable=False)
    proficiency: Mapped[LanguageProficiency] = mapped_column(Enum(LanguageProficiency))
    sort_order: Mapped[int] = mapped_column(Integer, default=0)

    user = relationship("User", backref="spoken_languages")


# ─── Volunteer & Community ───────────────────────
class VolunteerWork(Base):
    __tablename__ = "volunteer_work"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    organization: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    url: Mapped[str | None] = mapped_column(String(500))
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    is_current: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="volunteer_work")


# ─── Video Introduction ─────────────────────────
class VideoIntroduction(Base):
    __tablename__ = "video_introductions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    video_url: Mapped[str] = mapped_column(String(500), nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(String(500))
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    transcript: Mapped[str | None] = mapped_column(Text)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="video_introduction")


# ─── Rate Card / Services ───────────────────────
class ServiceOffering(Base):
    __tablename__ = "service_offerings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    service_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    rate_amount: Mapped[Decimal | None] = mapped_column(Numeric(10, 2))
    rate_currency: Mapped[str] = mapped_column(String(3), default="USD")
    rate_type: Mapped[str] = mapped_column(String(20), default="hourly")  # hourly, fixed, session
    min_engagement_hours: Mapped[int | None] = mapped_column(Integer)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)
    avg_rating: Mapped[Decimal | None] = mapped_column(Numeric(2, 1))
    total_sessions: Mapped[int] = mapped_column(Integer, default=0)
    response_time_hours: Mapped[int | None] = mapped_column(Integer)  # Average response time
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="service_offerings")


# ─── Case Studies (Detailed Project Breakdowns) ──
class CaseStudy(Base):
    __tablename__ = "case_studies"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    subtitle: Mapped[str | None] = mapped_column(String(500))
    client_name: Mapped[str | None] = mapped_column(String(255))
    client_logo_url: Mapped[str | None] = mapped_column(String(500))
    cover_image_url: Mapped[str | None] = mapped_column(String(500))
    challenge: Mapped[str | None] = mapped_column(Text)
    approach: Mapped[str | None] = mapped_column(Text)
    solution: Mapped[str | None] = mapped_column(Text)
    results: Mapped[str | None] = mapped_column(Text)
    testimonial_quote: Mapped[str | None] = mapped_column(Text)
    testimonial_author: Mapped[str | None] = mapped_column(String(255))
    technologies_used: Mapped[list | None] = mapped_column(JSONB)
    metrics: Mapped[list | None] = mapped_column(JSONB)  # [{label, value, improvement}]
    architecture_diagram_url: Mapped[str | None] = mapped_column(String(500))
    screenshots: Mapped[list | None] = mapped_column(JSONB)  # [{url, caption}]
    timeline_weeks: Mapped[int | None] = mapped_column(Integer)
    team_size: Mapped[int | None] = mapped_column(Integer)
    role_description: Mapped[str | None] = mapped_column(Text)
    live_url: Mapped[str | None] = mapped_column(String(500))
    github_url: Mapped[str | None] = mapped_column(String(500))
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True)
    published_date: Mapped[date | None] = mapped_column(Date)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", backref="case_studies")


# ─── Open Source Contributions ───────────────────
class OpenSourceContribution(Base):
    __tablename__ = "open_source_contributions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    repo_name: Mapped[str] = mapped_column(String(255), nullable=False)
    repo_owner: Mapped[str] = mapped_column(String(255), nullable=False)
    repo_url: Mapped[str] = mapped_column(String(500), nullable=False)
    contribution_type: Mapped[str] = mapped_column(String(50))  # maintainer, contributor, core_team
    description: Mapped[str | None] = mapped_column(Text)
    prs_merged: Mapped[int] = mapped_column(Integer, default=0)
    issues_resolved: Mapped[int] = mapped_column(Integer, default=0)
    repo_stars: Mapped[int] = mapped_column(Integer, default=0)
    role: Mapped[str | None] = mapped_column(String(100))  # "Maintainer", "Top Contributor"
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="oss_contributions")


# ─── Availability Schedule ───────────────────────
class AvailabilitySchedule(Base):
    __tablename__ = "availability_schedules"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    timezone: Mapped[str] = mapped_column(String(100), default="Asia/Kolkata")
    available_hours_json: Mapped[dict | None] = mapped_column(JSONB)  # {mon: [{start: "09:00", end: "17:00"}], ...}
    next_available_date: Mapped[date | None] = mapped_column(Date)
    booking_url: Mapped[str | None] = mapped_column(String(500))  # Calendly, Cal.com link
    max_hours_per_week: Mapped[int | None] = mapped_column(Integer)
    is_accepting_clients: Mapped[bool] = mapped_column(Boolean, default=True)
    preferred_contact_method: Mapped[str | None] = mapped_column(String(50))  # email, calendly, pravya
    intro_message: Mapped[str | None] = mapped_column(Text)  # Custom message for potential clients
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", backref="availability")


# ─── Contact Inquiries ──────────────────────────
class ContactInquiry(Base):
    __tablename__ = "contact_inquiries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    sender_name: Mapped[str] = mapped_column(String(255), nullable=False)
    sender_email: Mapped[str] = mapped_column(String(255), nullable=False)
    sender_company: Mapped[str | None] = mapped_column(String(255))
    inquiry_type: Mapped[str] = mapped_column(String(50))  # hiring, consulting, collaboration, speaking, other
    subject: Mapped[str] = mapped_column(String(500), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    is_archived: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="contact_inquiries")
