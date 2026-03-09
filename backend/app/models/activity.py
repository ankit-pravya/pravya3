"""Remaining ORM models: ActivityLog, ProfilePrivacySettings, UserEarning, Connection, OAuthAccount, RefreshToken."""

import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, Text, UniqueConstraint, func,
)
from sqlalchemy.dialects.postgresql import INET, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


# ─── Activity Log ────────────────────────────────────────
class ActivityType(str, enum.Enum):
    ASSESSMENT_TAKEN = "assessment_taken"
    REVIEW_GIVEN = "review_given"
    PROJECT_ADDED = "project_added"
    SKILL_UPDATED = "skill_updated"
    BADGE_EARNED = "badge_earned"
    ENDORSEMENT_RECEIVED = "endorsement_received"
    PROFILE_UPDATED = "profile_updated"
    CERTIFICATION_ADDED = "certification_added"


class ActivityLog(Base):
    __tablename__ = "activity_log"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    activity_type: Mapped[ActivityType] = mapped_column(Enum(ActivityType))
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="activities")


# ─── Profile Privacy Settings ────────────────────────────
class ProfileVisibility(str, enum.Enum):
    PUBLIC = "public"
    RECRUITERS_ONLY = "recruiters_only"
    PRIVATE = "private"


class ContactVisibility(str, enum.Enum):
    PUBLIC = "public"
    CONNECTIONS = "connections"
    PRIVATE = "private"


class EmailFrequency(str, enum.Enum):
    INSTANT = "instant"
    DAILY = "daily"
    WEEKLY = "weekly"
    NEVER = "never"


class ReminderTiming(str, enum.Enum):
    ONE_MONTH = "1_month"
    TWO_WEEKS = "2_weeks"
    ONE_WEEK = "1_week"


class PracticeDifficulty(str, enum.Enum):
    ADAPTIVE = "adaptive"
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class ProfilePrivacySettings(Base):
    __tablename__ = "profile_privacy_settings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    show_skill_scores: Mapped[bool] = mapped_column(Boolean, default=True)
    share_learning_progress: Mapped[bool] = mapped_column(Boolean, default=False)
    anonymous_peer_reviews: Mapped[bool] = mapped_column(Boolean, default=True)
    profile_visibility: Mapped[ProfileVisibility] = mapped_column(Enum(ProfileVisibility), default=ProfileVisibility.PUBLIC)
    email_visibility: Mapped[ContactVisibility] = mapped_column(Enum(ContactVisibility), default=ContactVisibility.CONNECTIONS)
    phone_visibility: Mapped[ContactVisibility] = mapped_column(Enum(ContactVisibility), default=ContactVisibility.PRIVATE)
    assessment_visibility: Mapped[ProfileVisibility] = mapped_column(Enum(ProfileVisibility), default=ProfileVisibility.PUBLIC)
    earnings_visibility: Mapped[str] = mapped_column(String(20), default="private")
    notification_email_frequency: Mapped[EmailFrequency] = mapped_column(Enum(EmailFrequency), default=EmailFrequency.DAILY)
    enable_retake_reminders: Mapped[bool] = mapped_column(Boolean, default=True)
    reminder_timing: Mapped[ReminderTiming] = mapped_column(Enum(ReminderTiming), default=ReminderTiming.ONE_MONTH)
    daily_practice_challenges: Mapped[bool] = mapped_column(Boolean, default=True)
    skill_gap_analysis_reports: Mapped[bool] = mapped_column(Boolean, default=True)
    learning_path_updates: Mapped[bool] = mapped_column(Boolean, default=False)
    practice_difficulty: Mapped[PracticeDifficulty] = mapped_column(Enum(PracticeDifficulty), default=PracticeDifficulty.ADAPTIVE)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="privacy_settings")


# ─── User Earnings ───────────────────────────────────────
class ServiceType(str, enum.Enum):
    MOCK_INTERVIEW = "mock_interview"
    CODE_REVIEW = "code_review"
    CONSULTING = "consulting"
    FREELANCE = "freelance"


class EarningStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    PAID_OUT = "paid_out"


class UserEarning(Base):
    __tablename__ = "user_earnings"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    service_type: Mapped[ServiceType] = mapped_column(Enum(ServiceType))
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    currency: Mapped[str] = mapped_column(String(3), default="USD")
    status: Mapped[EarningStatus] = mapped_column(Enum(EarningStatus), default=EarningStatus.PENDING)
    client_rating: Mapped[Decimal | None] = mapped_column(Numeric(2, 1))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="earnings")


# ─── Connections ─────────────────────────────────────────
class ConnectionStatus(str, enum.Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    DECLINED = "declined"
    BLOCKED = "blocked"


class Connection(Base):
    __tablename__ = "connections"
    __table_args__ = (UniqueConstraint("requester_id", "receiver_id", name="uq_connection"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    requester_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    receiver_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    status: Mapped[ConnectionStatus] = mapped_column(Enum(ConnectionStatus), default=ConnectionStatus.PENDING)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    requester = relationship("User", foreign_keys=[requester_id])
    receiver = relationship("User", foreign_keys=[receiver_id])


# ─── OAuth Accounts ──────────────────────────────────────
class OAuthProvider(str, enum.Enum):
    GITHUB = "github"
    GOOGLE = "google"
    LINKEDIN = "linkedin"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"
    STACKOVERFLOW = "stackoverflow"
    KAGGLE = "kaggle"


class OAuthAccount(Base):
    __tablename__ = "oauth_accounts"
    __table_args__ = (UniqueConstraint("provider", "provider_user_id", name="uq_oauth"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    provider: Mapped[OAuthProvider] = mapped_column(Enum(OAuthProvider))
    provider_user_id: Mapped[str] = mapped_column(String(255), nullable=False)
    access_token: Mapped[str | None] = mapped_column(Text)
    refresh_token: Mapped[str | None] = mapped_column(Text)
    token_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    profile_data: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="oauth_accounts")


# ─── Refresh Tokens ──────────────────────────────────────
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"))
    token_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    device_info: Mapped[str | None] = mapped_column(String(500))
    ip_address: Mapped[str | None] = mapped_column(INET)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_revoked: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="refresh_tokens")


# ─── Notifications ───────────────────────────────────────
class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    type: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str | None] = mapped_column(Text)
    action_url: Mapped[str | None] = mapped_column(String(500))
    is_read: Mapped[bool] = mapped_column(Boolean, default=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="notifications")


# ─── Saved Searches ──────────────────────────────────────
class SavedSearch(Base):
    __tablename__ = "saved_searches"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    name: Mapped[str | None] = mapped_column(String(255))
    query: Mapped[dict] = mapped_column(JSONB, nullable=False)
    notify_new_results: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", backref="saved_searches")
