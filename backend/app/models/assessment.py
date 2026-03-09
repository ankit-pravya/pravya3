"""Assessment Attempt ORM model."""

import enum
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, Numeric, String, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AssessmentType(str, enum.Enum):
    MCQ = "mcq"
    LIVE_CODING = "live_coding"
    SYSTEM_DESIGN = "system_design"
    CODE_REVIEW = "code_review"
    DEBUGGING = "debugging"


class AssessmentAttempt(Base):
    __tablename__ = "assessment_attempts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    skill_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("skills.id"), index=True)
    assessment_type: Mapped[AssessmentType] = mapped_column(Enum(AssessmentType))
    score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)
    max_score: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=100)
    percentage: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)
    duration_seconds: Mapped[int | None] = mapped_column(Integer)
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    badge_earned: Mapped[str | None] = mapped_column(String(100))
    percentile: Mapped[int | None] = mapped_column(Integer)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="assessment_attempts")
    skill = relationship("Skill")
    peer_reviews = relationship("PeerReview", back_populates="assessment_attempt")
