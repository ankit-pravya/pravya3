"""Pravya API — Main FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from app.api.v1.router import api_router
from app.config import get_settings
from app.database import close_db, init_db
from app.exceptions import register_exception_handlers
from app.middleware.rate_limiter import RateLimiterMiddleware, RequestLoggingMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.utils.cache import close_redis

settings = get_settings()

logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("pravya")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown."""
    logger.info("Starting Pravya API v%s (%s)", settings.APP_VERSION, settings.ENVIRONMENT)
    
    # Init DB (dev only — creates tables from ORM if possible, but don't crash if it fails)
    if settings.ENVIRONMENT == "development":
        try:
            await init_db()
            logger.info("Database tables initialized (dev mode)")
        except Exception as e:
            logger.warning("Auto-init DB skipped (run 'alembic upgrade head' manually): %s", str(e)[:200])
    
    yield
    
    # Cleanup
    await close_db()
    try:
        await close_redis()
    except Exception:
        pass
    logger.info("Pravya API shutdown complete")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Professional networking platform for tech professionals — verified skills, career intelligence, monetization.",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None,
    lifespan=lifespan,
)

# ─── Middleware (order matters: last added = first executed) ──
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(
    RateLimiterMiddleware,
    redis_client=None,  # Set during startup if Redis available
    auth_limit=settings.RATE_LIMIT_AUTHENTICATED,
    unauth_limit=settings.RATE_LIMIT_UNAUTHENTICATED,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Response-Time"],
)

# ─── Exception Handlers ──────────────────────────────────
register_exception_handlers(app)

# ─── Routes ──────────────────────────────────────────────
app.include_router(api_router)


@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint for load balancer."""
    return {"status": "healthy", "version": settings.APP_VERSION}


@app.get("/", tags=["System"])
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }
