"""Celery background tasks for Pravya."""

from celery import Celery
from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "pravya",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    task_soft_time_limit=240,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    beat_schedule={
        "recalculate-percentiles": {
            "task": "app.tasks.worker.recalculate_percentiles",
            "schedule": 3600.0,  # Every hour
        },
        "cleanup-expired-tokens": {
            "task": "app.tasks.worker.cleanup_expired_tokens",
            "schedule": 86400.0,  # Daily
        },
        "send-reassessment-reminders": {
            "task": "app.tasks.worker.send_reassessment_reminders",
            "schedule": 86400.0,
        },
    },
)


@celery_app.task(name="app.tasks.worker.send_email")
def send_email(to_email: str, subject: str, body_html: str):
    """Send email via AWS SES."""
    import boto3
    from botocore.exceptions import ClientError

    try:
        ses = boto3.client("ses", region_name=settings.AWS_REGION)
        ses.send_email(
            Source=f"{settings.EMAIL_FROM_NAME} <{settings.EMAIL_FROM}>",
            Destination={"ToAddresses": [to_email]},
            Message={
                "Subject": {"Data": subject},
                "Body": {"Html": {"Data": body_html}},
            },
        )
        return {"status": "sent", "to": to_email}
    except ClientError as e:
        return {"status": "error", "error": str(e)}


@celery_app.task(name="app.tasks.worker.send_verification_email")
def send_verification_email(user_email: str, user_name: str, token: str):
    """Send email verification link."""
    verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    html = f"""
    <div style="font-family:Inter,sans-serif;max-width:600px;margin:0 auto;padding:40px 20px">
        <div style="text-align:center;margin-bottom:30px">
            <div style="width:48px;height:48px;background:linear-gradient(135deg,#667eea,#764ba2);border-radius:12px;display:inline-flex;align-items:center;justify-content:center">
                <span style="color:#fff;font-weight:bold;font-size:20px">P</span>
            </div>
        </div>
        <h1 style="font-size:24px;color:#0F172A;text-align:center">Verify your email</h1>
        <p style="color:#475569;text-align:center">Hi {user_name}, click below to verify your Pravya account.</p>
        <div style="text-align:center;margin:30px 0">
            <a href="{verify_url}" style="background:linear-gradient(135deg,#667eea,#764ba2);color:#fff;padding:14px 32px;border-radius:10px;text-decoration:none;font-weight:600">Verify Email</a>
        </div>
        <p style="color:#94A3B8;font-size:13px;text-align:center">This link expires in 24 hours.</p>
    </div>
    """
    return send_email(user_email, "Verify your Pravya email", html)


@celery_app.task(name="app.tasks.worker.send_notification")
def send_notification(user_id: str, notification_type: str, title: str, body: str, action_url: str = None):
    """Create in-app notification and optionally send email."""
    import asyncio
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

    async def _create():
        engine = create_async_engine(settings.DATABASE_URL)
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            from app.models.activity import ProfilePrivacySettings
            # Import here to avoid circular
            db.execute(
                f"""INSERT INTO notifications (user_id, type, title, body, action_url)
                    VALUES ('{user_id}', '{notification_type}', '{title}', '{body}', '{action_url or ""}')"""
            )
            await db.commit()
        await engine.dispose()

    asyncio.run(_create())
    return {"status": "created"}


@celery_app.task(name="app.tasks.worker.recalculate_percentiles")
def recalculate_percentiles():
    """Recalculate percentile ranks for all user_skills."""
    import asyncio
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

    async def _recalc():
        engine = create_async_engine(settings.DATABASE_URL)
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            await db.execute(text("""
                UPDATE user_skills us
                SET percentile_rank = sub.pctile
                FROM (
                    SELECT id,
                        PERCENT_RANK() OVER (PARTITION BY skill_id ORDER BY score) * 100 AS pctile
                    FROM user_skills
                ) sub
                WHERE us.id = sub.id
            """))
            await db.commit()
        await engine.dispose()

    asyncio.run(_recalc())
    return {"status": "recalculated"}


@celery_app.task(name="app.tasks.worker.cleanup_expired_tokens")
def cleanup_expired_tokens():
    """Remove expired refresh tokens."""
    import asyncio
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

    async def _cleanup():
        engine = create_async_engine(settings.DATABASE_URL)
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            result = await db.execute(text(
                "DELETE FROM refresh_tokens WHERE expires_at < NOW() OR is_revoked = TRUE"
            ))
            await db.commit()
        await engine.dispose()

    asyncio.run(_cleanup())
    return {"status": "cleaned"}


@celery_app.task(name="app.tasks.worker.send_reassessment_reminders")
def send_reassessment_reminders():
    """Send reminders for skills due for reassessment."""
    import asyncio
    from sqlalchemy import select, text
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

    async def _remind():
        engine = create_async_engine(settings.DATABASE_URL)
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            result = await db.execute(text("""
                SELECT us.user_id, u.email, u.full_name, s.name as skill_name
                FROM user_skills us
                JOIN users u ON us.user_id = u.id
                JOIN skills s ON us.skill_id = s.id
                JOIN profile_privacy_settings pps ON pps.user_id = u.id
                WHERE us.next_reassessment_due <= NOW()
                AND pps.enable_retake_reminders = TRUE
                AND u.account_status = 'active'
                LIMIT 100
            """))
            rows = result.fetchall()
            for row in rows:
                send_email.delay(
                    row.email,
                    f"Time to reassess your {row.skill_name} skill!",
                    f"<p>Hi {row.full_name}, your {row.skill_name} assessment is due for retake.</p>"
                )
        await engine.dispose()

    asyncio.run(_remind())
    return {"status": "reminders_sent"}


@celery_app.task(name="app.tasks.worker.export_user_data")
def export_user_data(user_id: str, email: str):
    """Generate GDPR data export for a user."""
    import asyncio
    import json
    from sqlalchemy import select
    from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
    from app.utils.s3 import upload_file_to_s3

    async def _export():
        engine = create_async_engine(settings.DATABASE_URL)
        session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
        async with session_factory() as db:
            from app.models.user import User
            from app.models.skill import UserSkill
            from app.models.work_experience import WorkExperience
            from app.models.education import Education

            result = await db.execute(select(User).where(User.id == user_id))
            user = result.scalar_one_or_none()
            if not user:
                return {"status": "error", "message": "User not found"}

            export_data = {
                "user": {
                    "email": user.email,
                    "full_name": user.full_name,
                    "username": user.username,
                    "professional_title": user.professional_title,
                    "created_at": str(user.created_at),
                },
                "exported_at": str(asyncio.get_event_loop().time()),
            }

            json_bytes = json.dumps(export_data, indent=2, default=str).encode()
            url = await upload_file_to_s3(
                json_bytes, "application/json",
                f"exports/{user_id}", "data-export.json"
            )

            send_email.delay(
                email,
                "Your Pravya Data Export is Ready",
                f"<p>Your data export is ready. Download it here: <a href='{url}'>Download</a></p>"
            )

        await engine.dispose()
        return {"status": "exported"}

    asyncio.run(_export())
    return {"status": "queued"}
