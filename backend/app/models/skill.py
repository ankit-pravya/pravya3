"""Skill and UserSkill ORM models."""

import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class SkillCategory(str, enum.Enum):
    LANGUAGE = "language"
    FRAMEWORK = "framework"
    DATABASE = "database"
    CLOUD = "cloud"
    DEVOPS = "devops"
    TESTING = "testing"
    SYSTEM_DESIGN = "system_design"
    SOFT_SKILL = "soft_skill"
    OTHER = "other"


class SkillLevel(str, enum.Enum):
    LEARNING_PATH = "learning_path"
    DEVELOPING = "developing"
    COMPETENT = "competent"
    ADVANCED = "advanced"
    EXPERT = "expert"


class SkillTrend(str, enum.Enum):
    IMPROVING = "improving"
    STABLE = "stable"
    DECLINING = "declining"


class Visibility(str, enum.Enum):
    PUBLIC = "public"
    RECRUITERS_ONLY = "recruiters_only"
    CONNECTIONS = "connections"
    PRIVATE = "private"


class Skill(Base):
    __tablename__ = "skills"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    category: Mapped[SkillCategory] = mapped_column(Enum(SkillCategory))
    icon_url: Mapped[str | None] = mapped_column(String(500))
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user_skills = relationship("UserSkill", back_populates="skill")

    def __repr__(self) -> str:
        return f"<Skill {self.name}>"


class UserSkill(Base):
    __tablename__ = "user_skills"
    __table_args__ = (UniqueConstraint("user_id", "skill_id", name="uq_user_skill"),)

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    skill_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("skills.id"), index=True)
    score: Mapped[Decimal] = mapped_column(Numeric(3, 1), default=0)
    level: Mapped[SkillLevel] = mapped_column(Enum(SkillLevel), default=SkillLevel.LEARNING_PATH)
    percentile_rank: Mapped[int | None] = mapped_column(Integer)
    trend: Mapped[SkillTrend] = mapped_column(Enum(SkillTrend), default=SkillTrend.STABLE)
    last_assessed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    next_reassessment_due: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verification_hash: Mapped[str | None] = mapped_column(String(255))
    peer_endorsement_count: Mapped[int] = mapped_column(Integer, default=0)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    visibility: Mapped[Visibility] = mapped_column(Enum(Visibility), default=Visibility.PUBLIC)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    user = relationship("User", back_populates="skills")
    skill = relationship("Skill", back_populates="user_skills")
    score_components = relationship("SkillScoreComponent", back_populates="user_skill", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<UserSkill user={self.user_id} skill={self.skill_id} score={self.score}>"


class SkillScoreComponent(Base):
    __tablename__ = "skill_score_components"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_skill_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("user_skills.id", ondelete="CASCADE"))
    component_name: Mapped[str] = mapped_column(String(100))
    weight: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    score: Mapped[Decimal] = mapped_column(Numeric(3, 1))
    assessed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user_skill = relationship("UserSkill", back_populates="score_components")
