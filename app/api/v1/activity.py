from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.db.models import Asset, AssetEvent, User
from app.schemas.activity import ActivityListResponse, ActivityEventResponse

router = APIRouter(tags=["activity"])


@router.get("/assets/{asset_id}/activity", response_model=ActivityListResponse)
async def list_activity(
    asset_id: str,
    event_type: str | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    asset_result = await db.execute(select(Asset).where(Asset.asset_id == asset_id))
    asset = asset_result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    query = select(AssetEvent).where(AssetEvent.asset_id == asset.id)
    count_query = (
        select(func.count()).select_from(AssetEvent).where(AssetEvent.asset_id == asset.id)
    )

    if event_type:
        query = query.where(AssetEvent.event_type == event_type)
        count_query = count_query.where(AssetEvent.event_type == event_type)

    query = query.order_by(AssetEvent.occurred_at.desc()).limit(limit).offset(offset)

    result = await db.execute(query)
    total_result = await db.execute(count_query)

    return ActivityListResponse(
        items=result.scalars().all(),
        total=total_result.scalar_one(),
        limit=limit,
        offset=offset,
    )
