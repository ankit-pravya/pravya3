"""Application configuration using pydantic-settings."""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    All list-type configs are stored as comma-separated strings
    to avoid pydantic-settings JSON parsing issues with env vars.
    """

    # Application
    APP_NAME: str = "Pravya API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    API_PREFIX: str = "/api/v1"
    ALLOWED_ORIGINS: str = "http://localhost:3000"  # Comma-separated

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = 4

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://pravya:pravya_secret@localhost:5432/pravya_db"
    DATABASE_POOL_MIN: int = 5
    DATABASE_POOL_MAX: int = 20
    DATABASE_ECHO: bool = False

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 300

    # JWT / Auth
    JWT_SECRET_KEY: str = "change-this-in-production-use-secrets-manager"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # OAuth
    GITHUB_CLIENT_ID: str = ""
    GITHUB_CLIENT_SECRET: str = ""
    GOOGLE_CLIENT_ID: str = ""
    GOOGLE_CLIENT_SECRET: str = ""
    LINKEDIN_CLIENT_ID: str = ""
    LINKEDIN_CLIENT_SECRET: str = ""

    # AWS S3
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "ap-south-1"
    S3_BUCKET_NAME: str = "pravya-uploads"
    S3_PRESIGNED_URL_EXPIRY: int = 3600

    # AWS SES / Email
    EMAIL_FROM: str = "noreply@pravya.com"
    EMAIL_FROM_NAME: str = "Pravya"

    # Elasticsearch
    ELASTICSEARCH_URL: str = "http://localhost:9200"

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # Security
    BCRYPT_ROUNDS: int = 12
    MAX_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_DURATION_MINUTES: int = 15
    MAX_ACTIVE_SESSIONS: int = 5
    MAX_FILE_SIZE_MB: int = 5
    ENCRYPTION_KEY: str = "change-this-32-byte-key-for-prod!"

    # Rate Limiting
    RATE_LIMIT_AUTHENTICATED: int = 100
    RATE_LIMIT_UNAUTHENTICATED: int = 20

    # Frontend
    FRONTEND_URL: str = "http://localhost:3000"

    # Sentry
    SENTRY_DSN: Optional[str] = None

    @property
    def allowed_origins_list(self) -> list[str]:
        """Parse ALLOWED_ORIGINS comma-separated string into a list."""
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()
