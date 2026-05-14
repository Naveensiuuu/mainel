"""
AgriConnect — Farms Router
CRUD + GeoJSON endpoints for farm nodes.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models.farm import Farm

router = APIRouter(prefix="/api/farms", tags=["Farms"])


@router.get("")
async def list_farms(
    district: Optional[str] = Query(None),
    health_status: Optional[str] = Query(None),
    crop: Optional[str] = Query(None),
    limit: int = Query(200, le=500),
    db: AsyncSession = Depends(get_db),
):
    """List all farms with optional filters."""
    q = select(Farm)
    if district:
        q = q.where(Farm.district == district)
    if health_status:
        q = q.where(Farm.health_status == health_status)
    if crop:
        q = q.where(Farm.crop_primary == crop)
    q = q.limit(limit)
    result = await db.execute(q)
    farms = result.scalars().all()
    return [f.to_geojson_feature() for f in farms]


@router.get("/geojson")
async def farms_geojson(
    district: Optional[str] = Query(None),
    health_status: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Return farms as a GeoJSON FeatureCollection."""
    q = select(Farm)
    if district:
        q = q.where(Farm.district == district)
    if health_status:
        q = q.where(Farm.health_status == health_status)
    result = await db.execute(q)
    farms = result.scalars().all()
    return {
        "type": "FeatureCollection",
        "features": [f.to_geojson_feature() for f in farms],
        "total": len(farms),
    }


@router.get("/stats")
async def farm_stats(db: AsyncSession = Depends(get_db)):
    """Dashboard KPI stats."""
    total = (await db.execute(select(func.count(Farm.id)))).scalar()
    healthy = (await db.execute(
        select(func.count(Farm.id)).where(Farm.health_status == "healthy")
    )).scalar()
    at_risk = (await db.execute(
        select(func.count(Farm.id)).where(Farm.health_status == "at_risk")
    )).scalar()
    infected = (await db.execute(
        select(func.count(Farm.id)).where(Farm.health_status == "infected")
    )).scalar()
    avg_risk = (await db.execute(select(func.avg(Farm.risk_score)))).scalar() or 0.0

    # Per-district breakdown
    district_q = await db.execute(
        select(Farm.district, func.count(Farm.id)).group_by(Farm.district)
    )
    districts = [{"district": row[0], "count": row[1]} for row in district_q.all()]

    # Per-crop breakdown
    crop_q = await db.execute(
        select(Farm.crop_primary, func.count(Farm.id)).group_by(Farm.crop_primary)
    )
    crops = [{"crop": row[0], "count": row[1]} for row in crop_q.all()]

    return {
        "total_farms": total,
        "healthy": healthy,
        "at_risk": at_risk,
        "infected": infected,
        "avg_risk_score": round(avg_risk, 3),
        "districts": districts,
        "crops": crops,
    }


@router.get("/{farm_id}")
async def get_farm(farm_id: str, db: AsyncSession = Depends(get_db)):
    """Get a single farm by farm_id string (e.g. FARM-001)."""
    result = await db.execute(select(Farm).where(Farm.farm_id == farm_id))
    farm = result.scalar_one_or_none()
    if not farm:
        raise HTTPException(status_code=404, detail="Farm not found")
    return farm.to_geojson_feature()
