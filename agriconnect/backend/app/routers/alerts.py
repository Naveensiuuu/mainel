"""
AgriConnect — Alerts Router
Pest/disease outbreak alert endpoints.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.database import get_db
from app.models.alert import Alert
from app.models.farm import Farm

router = APIRouter(prefix="/api/alerts", tags=["Alerts"])


@router.get("")
async def list_alerts(
    severity: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    limit: int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
):
    """List alerts with optional severity/status filters."""
    q = select(Alert).order_by(desc(Alert.created_at))
    if severity:
        q = q.where(Alert.severity == severity)
    if status:
        q = q.where(Alert.status == status)
    q = q.limit(limit)
    result = await db.execute(q)
    alerts = result.scalars().all()
    return [a.to_dict() for a in alerts]


@router.get("/stats")
async def alert_stats(db: AsyncSession = Depends(get_db)):
    """Alert KPI stats for dashboard."""
    total = (await db.execute(select(func.count(Alert.id)))).scalar()
    critical = (await db.execute(
        select(func.count(Alert.id)).where(Alert.severity == "critical")
    )).scalar()
    high = (await db.execute(
        select(func.count(Alert.id)).where(Alert.severity == "high")
    )).scalar()
    pending = (await db.execute(
        select(func.count(Alert.id)).where(Alert.status == "pending")
    )).scalar()

    # Disease breakdown
    disease_q = await db.execute(
        select(Alert.disease_name, func.count(Alert.id))
        .group_by(Alert.disease_name)
        .order_by(desc(func.count(Alert.id)))
        .limit(10)
    )
    diseases = [{"disease": row[0], "count": row[1]} for row in disease_q.all()]

    # Severity breakdown
    sev_q = await db.execute(
        select(Alert.severity, func.count(Alert.id)).group_by(Alert.severity)
    )
    severity_counts = {row[0]: row[1] for row in sev_q.all()}

    return {
        "total_alerts": total,
        "critical": critical,
        "high": high,
        "pending_review": pending,
        "top_diseases": diseases,
        "severity_breakdown": severity_counts,
    }


@router.get("/recent")
async def recent_alerts(
    limit: int = Query(20, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Most recent N alerts for the live feed."""
    q = (
        select(Alert, Farm.farmer_name, Farm.district, Farm.village)
        .join(Farm, Alert.farm_id == Farm.id)
        .order_by(desc(Alert.created_at))
        .limit(limit)
    )
    result = await db.execute(q)
    rows = result.all()
    out = []
    for alert, farmer_name, district, village in rows:
        d = alert.to_dict()
        d["farmer_name"] = farmer_name
        d["district"] = district
        d["village"] = village
        out.append(d)
    return out


@router.get("/{alert_id}")
async def get_alert(alert_id: str, db: AsyncSession = Depends(get_db)):
    """Get single alert by UUID."""
    import uuid as _uuid
    try:
        uid = _uuid.UUID(alert_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID")
    result = await db.execute(select(Alert).where(Alert.id == uid))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert.to_dict()


@router.patch("/{alert_id}/status")
async def update_alert_status(
    alert_id: str,
    status: str = Query(..., regex="^(pending|reviewed|resolved|false_positive)$"),
    db: AsyncSession = Depends(get_db),
):
    """Update alert status (HITL review flow)."""
    import uuid as _uuid
    try:
        uid = _uuid.UUID(alert_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID")
    result = await db.execute(select(Alert).where(Alert.id == uid))
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    alert.status = status
    await db.commit()
    return {"success": True, "alert_id": alert_id, "new_status": status}
