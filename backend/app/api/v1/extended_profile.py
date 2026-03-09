"""Extended profile API routes — Publications, Awards, Recommendations, GitHub, Coding Platforms, Tools, Languages, Volunteer, Services, Case Studies, Contact."""

from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database import get_db
from app.dependencies import get_current_user, get_optional_user
from app.exceptions import NotFoundException
from app.models.extended_profile import (
    Publication, Award, Recommendation, GitHubStats, CodingPlatformProfile,
    DeveloperTool, SpokenLanguage, VolunteerWork, VideoIntroduction,
    ServiceOffering, CaseStudy, OpenSourceContribution, AvailabilitySchedule,
    ContactInquiry,
)
from app.models.user import User
from app.schemas.user import APIResponse
from app.utils.pagination import paginate

publications_router = APIRouter(prefix="/profile/me/publications", tags=["Publications"])
awards_router = APIRouter(prefix="/profile/me/awards", tags=["Awards"])
recommendations_router = APIRouter(prefix="/recommendations", tags=["Recommendations"])
github_router = APIRouter(prefix="/profile/me/github", tags=["GitHub"])
coding_platforms_router = APIRouter(prefix="/profile/me/coding-platforms", tags=["Coding Platforms"])
tools_router = APIRouter(prefix="/profile/me/tools", tags=["Developer Tools"])
languages_router = APIRouter(prefix="/profile/me/languages", tags=["Languages"])
volunteer_router = APIRouter(prefix="/profile/me/volunteer", tags=["Volunteer"])
services_router = APIRouter(prefix="/profile/me/services", tags=["Services"])
case_studies_router = APIRouter(prefix="/profile/me/case-studies", tags=["Case Studies"])
oss_router = APIRouter(prefix="/profile/me/open-source", tags=["Open Source"])
availability_router = APIRouter(prefix="/profile/me/availability", tags=["Availability"])
contact_router = APIRouter(prefix="/contact", tags=["Contact"])
video_router = APIRouter(prefix="/profile/me/video", tags=["Video Introduction"])


# ─── Pydantic Schemas ────────────────────────────

class PublicationCreate(BaseModel):
    publication_type: str
    title: str = Field(..., max_length=500)
    description: Optional[str] = None
    url: Optional[str] = None
    publication_name: Optional[str] = None
    cover_image_url: Optional[str] = None
    slides_url: Optional[str] = None
    video_url: Optional[str] = None
    published_date: Optional[str] = None
    co_authors: Optional[list] = None
    tags: Optional[list] = None
    is_featured: bool = False


class AwardCreate(BaseModel):
    title: str = Field(..., max_length=500)
    issuer: Optional[str] = None
    category: str
    description: Optional[str] = None
    url: Optional[str] = None
    date_received: Optional[str] = None
    is_featured: bool = False


class RecommendationRequest(BaseModel):
    recommender_name: str
    recommender_title: Optional[str] = None
    recommender_company: Optional[str] = None
    recommender_photo_url: Optional[str] = None
    recommender_linkedin_url: Optional[str] = None
    relationship_context: Optional[str] = None
    content: str = Field(..., min_length=50, max_length=5000)
    skills_highlighted: Optional[list] = None
    is_featured: bool = False


class ToolCreate(BaseModel):
    name: str = Field(..., max_length=255)
    category: str
    icon_url: Optional[str] = None
    url: Optional[str] = None
    description: Optional[str] = None
    years_used: Optional[int] = None
    is_primary: bool = False


class LanguageCreate(BaseModel):
    language: str = Field(..., max_length=100)
    proficiency: str


class VolunteerCreate(BaseModel):
    organization: str
    role: str
    description: Optional[str] = None
    url: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool = False


class ServiceCreate(BaseModel):
    service_name: str
    description: Optional[str] = None
    rate_amount: Optional[float] = None
    rate_currency: str = "USD"
    rate_type: str = "hourly"
    min_engagement_hours: Optional[int] = None
    is_available: bool = True
    response_time_hours: Optional[int] = None


class CaseStudyCreate(BaseModel):
    title: str = Field(..., max_length=500)
    slug: str = Field(..., max_length=255)
    subtitle: Optional[str] = None
    client_name: Optional[str] = None
    cover_image_url: Optional[str] = None
    challenge: Optional[str] = None
    approach: Optional[str] = None
    solution: Optional[str] = None
    results: Optional[str] = None
    testimonial_quote: Optional[str] = None
    testimonial_author: Optional[str] = None
    technologies_used: Optional[list] = None
    metrics: Optional[list] = None
    timeline_weeks: Optional[int] = None
    team_size: Optional[int] = None
    role_description: Optional[str] = None
    live_url: Optional[str] = None
    github_url: Optional[str] = None
    is_featured: bool = False


class OSSCreate(BaseModel):
    repo_name: str
    repo_owner: str
    repo_url: str
    contribution_type: str
    description: Optional[str] = None
    prs_merged: int = 0
    issues_resolved: int = 0
    repo_stars: int = 0
    role: Optional[str] = None
    is_featured: bool = False


class AvailabilityUpdate(BaseModel):
    timezone: Optional[str] = None
    available_hours_json: Optional[dict] = None
    next_available_date: Optional[str] = None
    booking_url: Optional[str] = None
    max_hours_per_week: Optional[int] = None
    is_accepting_clients: Optional[bool] = None
    preferred_contact_method: Optional[str] = None
    intro_message: Optional[str] = None


class ContactCreate(BaseModel):
    sender_name: str = Field(..., max_length=255)
    sender_email: EmailStr
    sender_company: Optional[str] = None
    inquiry_type: str
    subject: str = Field(..., max_length=500)
    message: str = Field(..., min_length=20, max_length=5000)


# ─── PUBLICATIONS ────────────────────────────────

@publications_router.get("", response_model=APIResponse)
async def list_publications(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Publication).where(Publication.user_id == current_user.id).order_by(Publication.sort_order, Publication.published_date.desc()))
    items = result.scalars().all()
    return APIResponse(success=True, data=[_pub_dict(p) for p in items])


@publications_router.post("", response_model=APIResponse)
async def add_publication(body: PublicationCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    pub = Publication(user_id=current_user.id, **body.model_dump())
    db.add(pub)
    await db.flush()
    return APIResponse(success=True, data={"id": str(pub.id)})


@publications_router.delete("/{pub_id}", response_model=APIResponse)
async def delete_publication(pub_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Publication).where(Publication.id == pub_id, Publication.user_id == current_user.id))
    pub = result.scalar_one_or_none()
    if not pub: raise NotFoundException("Publication")
    await db.delete(pub)
    return APIResponse(success=True, data={"message": "Deleted"})


# ─── AWARDS ──────────────────────────────────────

@awards_router.get("", response_model=APIResponse)
async def list_awards(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Award).where(Award.user_id == current_user.id).order_by(Award.date_received.desc()))
    return APIResponse(success=True, data=[_award_dict(a) for a in result.scalars().all()])


@awards_router.post("", response_model=APIResponse)
async def add_award(body: AwardCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    award = Award(user_id=current_user.id, **body.model_dump())
    db.add(award)
    await db.flush()
    return APIResponse(success=True, data={"id": str(award.id)})


@awards_router.delete("/{award_id}", response_model=APIResponse)
async def delete_award(award_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Award).where(Award.id == award_id, Award.user_id == current_user.id))
    award = result.scalar_one_or_none()
    if not award: raise NotFoundException("Award")
    await db.delete(award)
    return APIResponse(success=True, data={"message": "Deleted"})


# ─── RECOMMENDATIONS ────────────────────────────

@recommendations_router.post("/{username}", response_model=APIResponse)
async def give_recommendation(username: str, body: RecommendationRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    target = await db.execute(select(User).where(User.username == username))
    user = target.scalar_one_or_none()
    if not user: raise NotFoundException("User")
    rec = Recommendation(
        user_id=user.id, recommender_id=current_user.id,
        recommender_name=body.recommender_name, recommender_title=body.recommender_title,
        recommender_company=body.recommender_company, recommender_photo_url=body.recommender_photo_url,
        recommender_linkedin_url=body.recommender_linkedin_url, relationship_context=body.relationship_context,
        content=body.content, skills_highlighted=body.skills_highlighted, is_featured=body.is_featured,
    )
    db.add(rec)
    await db.flush()
    return APIResponse(success=True, data={"id": str(rec.id)})


# ─── GITHUB ──────────────────────────────────────

@github_router.get("", response_model=APIResponse)
async def get_github_stats(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(GitHubStats).where(GitHubStats.user_id == current_user.id))
    stats = result.scalar_one_or_none()
    if not stats:
        return APIResponse(success=True, data=None)
    return APIResponse(success=True, data=_github_dict(stats))


@github_router.put("", response_model=APIResponse)
async def update_github_stats(body: dict, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(GitHubStats).where(GitHubStats.user_id == current_user.id))
    stats = result.scalar_one_or_none()
    if not stats:
        stats = GitHubStats(user_id=current_user.id)
        db.add(stats)
    for key, value in body.items():
        if hasattr(stats, key):
            setattr(stats, key, value)
    stats.last_synced_at = datetime.now(timezone.utc)
    await db.flush()
    return APIResponse(success=True, data={"message": "GitHub stats updated"})


# ─── CODING PLATFORMS ────────────────────────────

@coding_platforms_router.get("", response_model=APIResponse)
async def list_coding_platforms(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CodingPlatformProfile).where(CodingPlatformProfile.user_id == current_user.id))
    return APIResponse(success=True, data=[_coding_dict(c) for c in result.scalars().all()])


@coding_platforms_router.post("", response_model=APIResponse)
async def add_coding_platform(body: dict, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cp = CodingPlatformProfile(user_id=current_user.id, **body)
    db.add(cp)
    await db.flush()
    return APIResponse(success=True, data={"id": str(cp.id)})


# ─── DEVELOPER TOOLS ────────────────────────────

@tools_router.get("", response_model=APIResponse)
async def list_tools(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DeveloperTool).where(DeveloperTool.user_id == current_user.id).order_by(DeveloperTool.sort_order))
    return APIResponse(success=True, data=[_tool_dict(t) for t in result.scalars().all()])


@tools_router.post("", response_model=APIResponse)
async def add_tool(body: ToolCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    tool = DeveloperTool(user_id=current_user.id, **body.model_dump())
    db.add(tool)
    await db.flush()
    return APIResponse(success=True, data={"id": str(tool.id)})


@tools_router.delete("/{tool_id}", response_model=APIResponse)
async def delete_tool(tool_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(DeveloperTool).where(DeveloperTool.id == tool_id, DeveloperTool.user_id == current_user.id))
    tool = result.scalar_one_or_none()
    if not tool: raise NotFoundException("Tool")
    await db.delete(tool)
    return APIResponse(success=True, data={"message": "Deleted"})


# ─── SPOKEN LANGUAGES ───────────────────────────

@languages_router.get("", response_model=APIResponse)
async def list_languages(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SpokenLanguage).where(SpokenLanguage.user_id == current_user.id).order_by(SpokenLanguage.sort_order))
    return APIResponse(success=True, data=[{"id": str(l.id), "language": l.language, "proficiency": l.proficiency.value} for l in result.scalars().all()])


@languages_router.post("", response_model=APIResponse)
async def add_language(body: LanguageCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    lang = SpokenLanguage(user_id=current_user.id, **body.model_dump())
    db.add(lang)
    await db.flush()
    return APIResponse(success=True, data={"id": str(lang.id)})


# ─── VOLUNTEER ───────────────────────────────────

@volunteer_router.get("", response_model=APIResponse)
async def list_volunteer(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(VolunteerWork).where(VolunteerWork.user_id == current_user.id))
    return APIResponse(success=True, data=[_volunteer_dict(v) for v in result.scalars().all()])


@volunteer_router.post("", response_model=APIResponse)
async def add_volunteer(body: VolunteerCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    vol = VolunteerWork(user_id=current_user.id, **body.model_dump())
    db.add(vol)
    await db.flush()
    return APIResponse(success=True, data={"id": str(vol.id)})


# ─── SERVICES / RATE CARD ───────────────────────

@services_router.get("", response_model=APIResponse)
async def list_services(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ServiceOffering).where(ServiceOffering.user_id == current_user.id).order_by(ServiceOffering.sort_order))
    return APIResponse(success=True, data=[_service_dict(s) for s in result.scalars().all()])


@services_router.post("", response_model=APIResponse)
async def add_service(body: ServiceCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    svc = ServiceOffering(user_id=current_user.id, **body.model_dump())
    db.add(svc)
    await db.flush()
    return APIResponse(success=True, data={"id": str(svc.id)})


# ─── CASE STUDIES ────────────────────────────────

@case_studies_router.get("", response_model=APIResponse)
async def list_case_studies(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(CaseStudy).where(CaseStudy.user_id == current_user.id).order_by(CaseStudy.sort_order))
    return APIResponse(success=True, data=[_case_study_dict(c) for c in result.scalars().all()])


@case_studies_router.post("", response_model=APIResponse)
async def add_case_study(body: CaseStudyCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cs = CaseStudy(user_id=current_user.id, **body.model_dump())
    db.add(cs)
    await db.flush()
    return APIResponse(success=True, data={"id": str(cs.id)})


# ─── OPEN SOURCE CONTRIBUTIONS ──────────────────

@oss_router.get("", response_model=APIResponse)
async def list_oss(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(OpenSourceContribution).where(OpenSourceContribution.user_id == current_user.id))
    return APIResponse(success=True, data=[_oss_dict(o) for o in result.scalars().all()])


@oss_router.post("", response_model=APIResponse)
async def add_oss(body: OSSCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    contrib = OpenSourceContribution(user_id=current_user.id, **body.model_dump())
    db.add(contrib)
    await db.flush()
    return APIResponse(success=True, data={"id": str(contrib.id)})


# ─── AVAILABILITY ────────────────────────────────

@availability_router.get("", response_model=APIResponse)
async def get_availability(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AvailabilitySchedule).where(AvailabilitySchedule.user_id == current_user.id))
    avail = result.scalar_one_or_none()
    if not avail:
        return APIResponse(success=True, data=None)
    return APIResponse(success=True, data=_availability_dict(avail))


@availability_router.put("", response_model=APIResponse)
async def update_availability(body: AvailabilityUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AvailabilitySchedule).where(AvailabilitySchedule.user_id == current_user.id))
    avail = result.scalar_one_or_none()
    if not avail:
        avail = AvailabilitySchedule(user_id=current_user.id)
        db.add(avail)
    for key, value in body.model_dump(exclude_unset=True).items():
        if hasattr(avail, key) and value is not None:
            setattr(avail, key, value)
    return APIResponse(success=True, data={"message": "Availability updated"})


# ─── VIDEO INTRODUCTION ─────────────────────────

@video_router.get("", response_model=APIResponse)
async def get_video(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(VideoIntroduction).where(VideoIntroduction.user_id == current_user.id))
    video = result.scalar_one_or_none()
    if not video:
        return APIResponse(success=True, data=None)
    return APIResponse(success=True, data={"video_url": video.video_url, "thumbnail_url": video.thumbnail_url, "duration_seconds": video.duration_seconds})


@video_router.put("", response_model=APIResponse)
async def update_video(body: dict, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(VideoIntroduction).where(VideoIntroduction.user_id == current_user.id))
    video = result.scalar_one_or_none()
    if not video:
        video = VideoIntroduction(user_id=current_user.id, video_url=body.get("video_url", ""))
        db.add(video)
    for key, value in body.items():
        if hasattr(video, key):
            setattr(video, key, value)
    return APIResponse(success=True, data={"message": "Video updated"})


# ─── CONTACT FORM (public, no auth) ─────────────

@contact_router.post("/{username}", response_model=APIResponse)
async def send_contact_inquiry(username: str, body: ContactCreate, db: AsyncSession = Depends(get_db)):
    target = await db.execute(select(User).where(User.username == username))
    user = target.scalar_one_or_none()
    if not user: raise NotFoundException("User")
    inquiry = ContactInquiry(user_id=user.id, **body.model_dump())
    db.add(inquiry)
    await db.flush()
    return APIResponse(success=True, data={"message": "Inquiry sent successfully"})


@contact_router.get("/me/inquiries", response_model=APIResponse)
async def list_my_inquiries(
    is_read: bool | None = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(ContactInquiry).where(ContactInquiry.user_id == current_user.id, ContactInquiry.is_archived == False)
    if is_read is not None:
        query = query.where(ContactInquiry.is_read == is_read)
    result = await db.execute(query.order_by(ContactInquiry.created_at.desc()))
    return APIResponse(success=True, data=[
        {"id": str(i.id), "sender_name": i.sender_name, "sender_email": i.sender_email,
         "sender_company": i.sender_company, "inquiry_type": i.inquiry_type,
         "subject": i.subject, "message": i.message, "is_read": i.is_read,
         "created_at": i.created_at.isoformat()}
        for i in result.scalars().all()
    ])


# ─── PUBLIC FULL PROFILE (comprehensive) ────────

@publications_router.get("/public/{username}", response_model=APIResponse)
async def get_full_public_profile_extended(username: str, db: AsyncSession = Depends(get_db)):
    """Fetch ALL extended profile data for a public profile view."""
    user_result = await db.execute(select(User).where(User.username == username))
    user = user_result.scalar_one_or_none()
    if not user:
        raise NotFoundException("User")

    uid = user.id
    data = {}

    # Publications
    pubs = await db.execute(select(Publication).where(Publication.user_id == uid).order_by(Publication.published_date.desc()))
    data["publications"] = [_pub_dict(p) for p in pubs.scalars().all()]

    # Awards
    awards = await db.execute(select(Award).where(Award.user_id == uid).order_by(Award.date_received.desc()))
    data["awards"] = [_award_dict(a) for a in awards.scalars().all()]

    # Recommendations
    recs = await db.execute(select(Recommendation).where(Recommendation.user_id == uid, Recommendation.is_visible == True).order_by(Recommendation.created_at.desc()))
    data["recommendations"] = [_rec_dict(r) for r in recs.scalars().all()]

    # GitHub
    gh = await db.execute(select(GitHubStats).where(GitHubStats.user_id == uid))
    gh_stats = gh.scalar_one_or_none()
    data["github"] = _github_dict(gh_stats) if gh_stats else None

    # Coding platforms
    cp = await db.execute(select(CodingPlatformProfile).where(CodingPlatformProfile.user_id == uid))
    data["coding_platforms"] = [_coding_dict(c) for c in cp.scalars().all()]

    # Tools
    tools = await db.execute(select(DeveloperTool).where(DeveloperTool.user_id == uid).order_by(DeveloperTool.sort_order))
    data["tools"] = [_tool_dict(t) for t in tools.scalars().all()]

    # Languages
    langs = await db.execute(select(SpokenLanguage).where(SpokenLanguage.user_id == uid).order_by(SpokenLanguage.sort_order))
    data["languages"] = [{"language": l.language, "proficiency": l.proficiency.value} for l in langs.scalars().all()]

    # Volunteer
    vols = await db.execute(select(VolunteerWork).where(VolunteerWork.user_id == uid))
    data["volunteer"] = [_volunteer_dict(v) for v in vols.scalars().all()]

    # Services
    svcs = await db.execute(select(ServiceOffering).where(ServiceOffering.user_id == uid, ServiceOffering.is_available == True).order_by(ServiceOffering.sort_order))
    data["services"] = [_service_dict(s) for s in svcs.scalars().all()]

    # Case studies
    cases = await db.execute(select(CaseStudy).where(CaseStudy.user_id == uid, CaseStudy.is_published == True).order_by(CaseStudy.sort_order))
    data["case_studies"] = [_case_study_dict(c) for c in cases.scalars().all()]

    # OSS
    oss = await db.execute(select(OpenSourceContribution).where(OpenSourceContribution.user_id == uid))
    data["oss_contributions"] = [_oss_dict(o) for o in oss.scalars().all()]

    # Availability
    avail = await db.execute(select(AvailabilitySchedule).where(AvailabilitySchedule.user_id == uid))
    avail_obj = avail.scalar_one_or_none()
    data["availability"] = _availability_dict(avail_obj) if avail_obj else None

    # Video
    vid = await db.execute(select(VideoIntroduction).where(VideoIntroduction.user_id == uid, VideoIntroduction.is_visible == True))
    vid_obj = vid.scalar_one_or_none()
    data["video_introduction"] = {"video_url": vid_obj.video_url, "thumbnail_url": vid_obj.thumbnail_url, "duration_seconds": vid_obj.duration_seconds} if vid_obj else None

    return APIResponse(success=True, data=data)


# ─── Serialization Helpers ───────────────────────

def _pub_dict(p):
    return {"id": str(p.id), "publication_type": p.publication_type.value, "title": p.title, "description": p.description, "url": p.url, "publication_name": p.publication_name, "cover_image_url": p.cover_image_url, "slides_url": p.slides_url, "video_url": p.video_url, "published_date": p.published_date.isoformat() if p.published_date else None, "co_authors": p.co_authors, "tags": p.tags, "view_count": p.view_count, "like_count": p.like_count, "is_featured": p.is_featured}

def _award_dict(a):
    return {"id": str(a.id), "title": a.title, "issuer": a.issuer, "category": a.category.value, "description": a.description, "url": a.url, "image_url": a.image_url, "date_received": a.date_received.isoformat() if a.date_received else None, "is_featured": a.is_featured}

def _rec_dict(r):
    return {"id": str(r.id), "recommender_name": r.recommender_name, "recommender_title": r.recommender_title, "recommender_company": r.recommender_company, "recommender_photo_url": r.recommender_photo_url, "recommender_linkedin_url": r.recommender_linkedin_url, "relationship_context": r.relationship_context, "content": r.content, "skills_highlighted": r.skills_highlighted, "is_verified": r.is_verified, "is_featured": r.is_featured, "created_at": r.created_at.isoformat()}

def _github_dict(g):
    return {"github_username": g.github_username, "public_repos": g.public_repos, "total_stars": g.total_stars, "total_forks": g.total_forks, "followers": g.followers, "following": g.following, "total_contributions_last_year": g.total_contributions_last_year, "total_prs_merged": g.total_prs_merged, "total_issues_opened": g.total_issues_opened, "total_code_reviews": g.total_code_reviews, "longest_streak_days": g.longest_streak_days, "current_streak_days": g.current_streak_days, "top_languages": g.top_languages, "pinned_repos": g.pinned_repos, "contribution_calendar": g.contribution_calendar, "organizations": g.organizations, "last_synced_at": g.last_synced_at.isoformat() if g.last_synced_at else None}

def _coding_dict(c):
    return {"id": str(c.id), "platform": c.platform.value, "username": c.username, "profile_url": c.profile_url, "rating": c.rating, "max_rating": c.max_rating, "rank": c.rank, "problems_solved": c.problems_solved, "contests_participated": c.contests_participated, "global_ranking": c.global_ranking, "badges": c.badges, "stats": c.stats_json}

def _tool_dict(t):
    return {"id": str(t.id), "name": t.name, "category": t.category.value, "icon_url": t.icon_url, "url": t.url, "description": t.description, "years_used": t.years_used, "is_primary": t.is_primary}

def _volunteer_dict(v):
    return {"id": str(v.id), "organization": v.organization, "role": v.role, "description": v.description, "url": v.url, "start_date": v.start_date.isoformat() if v.start_date else None, "end_date": v.end_date.isoformat() if v.end_date else None, "is_current": v.is_current}

def _service_dict(s):
    return {"id": str(s.id), "service_name": s.service_name, "description": s.description, "rate_amount": float(s.rate_amount) if s.rate_amount else None, "rate_currency": s.rate_currency, "rate_type": s.rate_type, "min_engagement_hours": s.min_engagement_hours, "is_available": s.is_available, "avg_rating": float(s.avg_rating) if s.avg_rating else None, "total_sessions": s.total_sessions, "response_time_hours": s.response_time_hours}

def _case_study_dict(c):
    return {"id": str(c.id), "title": c.title, "slug": c.slug, "subtitle": c.subtitle, "client_name": c.client_name, "client_logo_url": c.client_logo_url, "cover_image_url": c.cover_image_url, "challenge": c.challenge, "approach": c.approach, "solution": c.solution, "results": c.results, "testimonial_quote": c.testimonial_quote, "testimonial_author": c.testimonial_author, "technologies_used": c.technologies_used, "metrics": c.metrics, "architecture_diagram_url": c.architecture_diagram_url, "screenshots": c.screenshots, "timeline_weeks": c.timeline_weeks, "team_size": c.team_size, "role_description": c.role_description, "live_url": c.live_url, "github_url": c.github_url, "is_featured": c.is_featured, "published_date": c.published_date.isoformat() if c.published_date else None}

def _oss_dict(o):
    return {"id": str(o.id), "repo_name": o.repo_name, "repo_owner": o.repo_owner, "repo_url": o.repo_url, "contribution_type": o.contribution_type, "description": o.description, "prs_merged": o.prs_merged, "issues_resolved": o.issues_resolved, "repo_stars": o.repo_stars, "role": o.role, "is_featured": o.is_featured}

def _availability_dict(a):
    return {"timezone": a.timezone, "available_hours_json": a.available_hours_json, "next_available_date": a.next_available_date.isoformat() if a.next_available_date else None, "booking_url": a.booking_url, "max_hours_per_week": a.max_hours_per_week, "is_accepting_clients": a.is_accepting_clients, "preferred_contact_method": a.preferred_contact_method, "intro_message": a.intro_message}
