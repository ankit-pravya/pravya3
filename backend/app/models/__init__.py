"""All ORM models — must be imported here for Alembic autogenerate to detect them."""

# Core models
from app.models.user import User, RemotePreference, AccountStatus
from app.models.skill import Skill, UserSkill, SkillScoreComponent, SkillCategory, SkillLevel, SkillTrend, Visibility
from app.models.work_experience import WorkExperience, EmploymentType
from app.models.education import Education
from app.models.certification import Certification
from app.models.portfolio import PortfolioProject, ProjectType
from app.models.assessment import AssessmentAttempt, AssessmentType
from app.models.endorsement import Endorsement, PeerReview, ReviewStatus
from app.models.activity import (
    ActivityLog, ActivityType,
    ProfilePrivacySettings, ProfileVisibility, ContactVisibility, EmailFrequency,
    ReminderTiming, PracticeDifficulty,
    UserEarning, ServiceType, EarningStatus,
    Connection, ConnectionStatus,
    OAuthAccount, OAuthProvider,
    RefreshToken,
    Notification,
    SavedSearch,
)

# Extended profile models
from app.models.extended_profile import (
    Publication, PublicationType,
    Award, AwardCategory,
    Recommendation,
    GitHubStats,
    CodingPlatformProfile, CodingPlatform,
    DeveloperTool, ToolCategory,
    SpokenLanguage, LanguageProficiency,
    VolunteerWork,
    VideoIntroduction,
    ServiceOffering,
    CaseStudy,
    OpenSourceContribution,
    AvailabilitySchedule,
    ContactInquiry,
)

__all__ = [
    # Core
    "User", "RemotePreference", "AccountStatus",
    "Skill", "UserSkill", "SkillScoreComponent", "SkillCategory", "SkillLevel", "SkillTrend", "Visibility",
    "WorkExperience", "EmploymentType",
    "Education",
    "Certification",
    "PortfolioProject", "ProjectType",
    "AssessmentAttempt", "AssessmentType",
    "Endorsement", "PeerReview", "ReviewStatus",
    "ActivityLog", "ActivityType",
    "ProfilePrivacySettings", "ProfileVisibility", "ContactVisibility",
    "EmailFrequency", "ReminderTiming", "PracticeDifficulty",
    "UserEarning", "ServiceType", "EarningStatus",
    "Connection", "ConnectionStatus",
    "OAuthAccount", "OAuthProvider",
    "RefreshToken",
    # Extended
    "Publication", "PublicationType",
    "Award", "AwardCategory",
    "Recommendation",
    "GitHubStats",
    "CodingPlatformProfile", "CodingPlatform",
    "DeveloperTool", "ToolCategory",
    "SpokenLanguage", "LanguageProficiency",
    "VolunteerWork",
    "VideoIntroduction",
    "ServiceOffering",
    "CaseStudy",
    "OpenSourceContribution",
    "AvailabilitySchedule",
    "ContactInquiry",
]
