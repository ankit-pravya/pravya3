"""Connections API routes."""

from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, or_, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.exceptions import NotFoundException, ValidationException
from app.models.activity import Connection, ConnectionStatus
from app.models.user import User
from app.schemas.user import APIResponse, PaginationMeta
from app.utils.pagination import paginate

router = APIRouter(prefix="/connections", tags=["Connections"])


@router.get("", response_model=APIResponse)
async def list_connections(
    status: str = "accepted",
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List user's connections."""
    query = (
        select(Connection)
        .where(
            or_(
                Connection.requester_id == current_user.id,
                Connection.receiver_id == current_user.id,
            ),
            Connection.status == status,
        )
        .order_by(Connection.updated_at.desc())
    )
    result = await paginate(db, query, page, per_page)

    # Resolve connected user info
    other_ids = set()
    for c in result.items:
        other_ids.add(c.requester_id if c.receiver_id == current_user.id else c.receiver_id)

    users_result = await db.execute(select(User).where(User.id.in_(other_ids)))
    users_map = {u.id: u for u in users_result.scalars().all()}

    data = []
    for c in result.items:
        other_id = c.requester_id if c.receiver_id == current_user.id else c.receiver_id
        other = users_map.get(other_id)
        data.append({
            "connection_id": str(c.id),
            "user": {
                "id": str(other.id),
                "full_name": other.full_name,
                "username": other.username,
                "professional_title": other.professional_title,
                "profile_photo_url": other.profile_photo_url,
            } if other else None,
            "status": c.status.value,
            "created_at": c.created_at.isoformat(),
        })

    return APIResponse(
        success=True, data=data,
        meta=PaginationMeta(page=result.page, per_page=result.per_page, total=result.total, total_pages=result.total_pages),
    )


@router.post("/request/{user_id}", response_model=APIResponse)
async def send_connection_request(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Send a connection request."""
    if user_id == current_user.id:
        raise ValidationException("Cannot connect with yourself")

    # Check target user exists
    target = await db.execute(select(User).where(User.id == user_id))
    if not target.scalar_one_or_none():
        raise NotFoundException("User")

    # Check existing
    existing = await db.execute(
        select(Connection).where(
            or_(
                and_(Connection.requester_id == current_user.id, Connection.receiver_id == user_id),
                and_(Connection.requester_id == user_id, Connection.receiver_id == current_user.id),
            )
        )
    )
    if existing.scalar_one_or_none():
        return APIResponse(success=False, errors=[{"message": "Connection already exists", "code": "DUPLICATE"}])

    conn = Connection(requester_id=current_user.id, receiver_id=user_id)
    db.add(conn)
    await db.flush()
    return APIResponse(success=True, data={"id": str(conn.id), "message": "Connection request sent"})


@router.put("/{connection_id}/accept", response_model=APIResponse)
async def accept_connection(
    connection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Accept a connection request."""
    result = await db.execute(
        select(Connection).where(
            Connection.id == connection_id,
            Connection.receiver_id == current_user.id,
            Connection.status == ConnectionStatus.PENDING,
        )
    )
    conn = result.scalar_one_or_none()
    if not conn:
        raise NotFoundException("Connection request")
    conn.status = ConnectionStatus.ACCEPTED
    return APIResponse(success=True, data={"message": "Connection accepted"})


@router.put("/{connection_id}/decline", response_model=APIResponse)
async def decline_connection(
    connection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Decline a connection request."""
    result = await db.execute(
        select(Connection).where(
            Connection.id == connection_id,
            Connection.receiver_id == current_user.id,
            Connection.status == ConnectionStatus.PENDING,
        )
    )
    conn = result.scalar_one_or_none()
    if not conn:
        raise NotFoundException("Connection request")
    conn.status = ConnectionStatus.DECLINED
    return APIResponse(success=True, data={"message": "Connection declined"})


@router.delete("/{connection_id}", response_model=APIResponse)
async def remove_connection(
    connection_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Remove an existing connection."""
    result = await db.execute(
        select(Connection).where(
            Connection.id == connection_id,
            or_(
                Connection.requester_id == current_user.id,
                Connection.receiver_id == current_user.id,
            ),
        )
    )
    conn = result.scalar_one_or_none()
    if not conn:
        raise NotFoundException("Connection")
    await db.delete(conn)
    return APIResponse(success=True, data={"message": "Connection removed"})


@router.get("/pending", response_model=APIResponse)
async def pending_requests(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get pending connection requests."""
    result = await db.execute(
        select(Connection)
        .where(Connection.receiver_id == current_user.id, Connection.status == ConnectionStatus.PENDING)
        .order_by(Connection.created_at.desc())
    )
    connections = result.scalars().all()

    requester_ids = [c.requester_id for c in connections]
    users_result = await db.execute(select(User).where(User.id.in_(requester_ids)))
    users_map = {u.id: u for u in users_result.scalars().all()}

    data = [
        {
            "connection_id": str(c.id),
            "requester": {
                "id": str(users_map[c.requester_id].id),
                "full_name": users_map[c.requester_id].full_name,
                "username": users_map[c.requester_id].username,
                "professional_title": users_map[c.requester_id].professional_title,
                "profile_photo_url": users_map[c.requester_id].profile_photo_url,
            } if c.requester_id in users_map else None,
            "created_at": c.created_at.isoformat(),
        }
        for c in connections
    ]
    return APIResponse(success=True, data=data)
