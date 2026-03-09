"""Aggregate all v1 API routers."""

from fastapi import APIRouter

from app.api.v1.auth import router as auth_router
from app.api.v1.profile import router as profile_router
from app.api.v1.skills import router as skills_router
from app.api.v1.experience import router as experience_router
from app.api.v1.education import education_router, certification_router
from app.api.v1.portfolio import router as portfolio_router
from app.api.v1.assessments import (
    assessments_router,
    endorsements_router,
    reviews_router,
    activity_router,
    privacy_router,
)
from app.api.v1.connections import router as connections_router
from app.api.v1.search import router as search_router
from app.api.v1.oauth import router as oauth_router
from app.api.v1.onboarding import router as onboarding_router
from app.api.v1.email_verification import router as email_router
from app.api.v1.extended_profile import (
    publications_router, awards_router, recommendations_router,
    github_router, coding_platforms_router, tools_router,
    languages_router, volunteer_router, services_router,
    case_studies_router, oss_router, availability_router,
    contact_router, video_router,
)

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth_router)
api_router.include_router(profile_router)
api_router.include_router(skills_router)
api_router.include_router(experience_router)
api_router.include_router(education_router)
api_router.include_router(certification_router)
api_router.include_router(portfolio_router)
api_router.include_router(assessments_router)
api_router.include_router(endorsements_router)
api_router.include_router(reviews_router)
api_router.include_router(activity_router)
api_router.include_router(privacy_router)
api_router.include_router(connections_router)
api_router.include_router(search_router)
api_router.include_router(publications_router)
api_router.include_router(awards_router)
api_router.include_router(recommendations_router)
api_router.include_router(github_router)
api_router.include_router(coding_platforms_router)
api_router.include_router(tools_router)
api_router.include_router(languages_router)
api_router.include_router(volunteer_router)
api_router.include_router(services_router)
api_router.include_router(case_studies_router)
api_router.include_router(oss_router)
api_router.include_router(availability_router)
api_router.include_router(contact_router)
api_router.include_router(video_router)
api_router.include_router(oauth_router)
api_router.include_router(onboarding_router)
api_router.include_router(email_router)
