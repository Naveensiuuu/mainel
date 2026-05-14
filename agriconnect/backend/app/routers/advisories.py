"""
AgriConnect — Advisories Router
AI-generated farm advisory endpoints (HITL review flow).
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.database import get_db
from app.models.advisory import Advisory
from app.models.farm import Farm

router = APIRouter(prefix="/api/advisories", tags=["Advisories"])


@router.get("")
async def list_advisories(
    review_status: Optional[str] = Query(None),
    urgency_level: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
):
    """List advisories with optional filters."""
    q = select(Advisory).order_by(desc(Advisory.created_at))
    if review_status:
        q = q.where(Advisory.review_status == review_status)
    if urgency_level:
        q = q.where(Advisory.urgency_level == urgency_level)
    q = q.limit(limit)
    result = await db.execute(q)
    advisories = result.scalars().all()
    return [a.to_dict() for a in advisories]


@router.get("/stats")
async def advisory_stats(db: AsyncSession = Depends(get_db)):
    """Advisory KPI stats."""
    total = (await db.execute(select(func.count(Advisory.id)))).scalar()
    pending = (await db.execute(
        select(func.count(Advisory.id)).where(Advisory.review_status == "pending")
    )).scalar()
    approved = (await db.execute(
        select(func.count(Advisory.id)).where(Advisory.review_status == "approved")
    )).scalar()
    delivered = (await db.execute(
        select(func.count(Advisory.id)).where(Advisory.delivered_to_farmer == True)  # noqa: E712
    )).scalar()

    urgency_q = await db.execute(
        select(Advisory.urgency_level, func.count(Advisory.id))
        .group_by(Advisory.urgency_level)
    )
    urgency = {row[0]: row[1] for row in urgency_q.all()}

    return {
        "total_advisories": total,
        "pending_review": pending,
        "approved": approved,
        "delivered_to_farmer": delivered,
        "urgency_breakdown": urgency,
    }


@router.get("/{advisory_id}")
async def get_advisory(advisory_id: str, db: AsyncSession = Depends(get_db)):
    """Get single advisory by UUID."""
    import uuid as _uuid
    try:
        uid = _uuid.UUID(advisory_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID")
    result = await db.execute(select(Advisory).where(Advisory.id == uid))
    advisory = result.scalar_one_or_none()
    if not advisory:
        raise HTTPException(status_code=404, detail="Advisory not found")
    return advisory.to_dict()


@router.patch("/{advisory_id}/review")
async def review_advisory(
    advisory_id: str,
    review_status: str = Query(..., regex="^(approved|rejected|edited_approved)$"),
    reviewed_by: str = Query("Agronomist"),
    db: AsyncSession = Depends(get_db),
):
    """Human-in-the-loop review: approve/reject an advisory."""
    import uuid as _uuid
    from datetime import datetime
    try:
        uid = _uuid.UUID(advisory_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID")
    result = await db.execute(select(Advisory).where(Advisory.id == uid))
    advisory = result.scalar_one_or_none()
    if not advisory:
        raise HTTPException(status_code=404, detail="Advisory not found")
    advisory.review_status = review_status
    advisory.reviewed_by = reviewed_by
    advisory.reviewed_at = datetime.utcnow()
    await db.commit()
    return {
        "success": True,
        "advisory_id": advisory_id,
        "review_status": review_status,
        "reviewed_by": reviewed_by,
    }
