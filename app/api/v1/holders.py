from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.db.models import Asset, AssetHolder, User
from app.schemas.holder import HolderListResponse, HolderResponse

router = APIRouter(tags=["holders"])


@router.get("/assets/{asset_id}/holders", response_model=HolderListResponse)
async def list_holders(
    asset_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    asset_result = await db.execute(select(Asset).where(Asset.asset_id == asset_id))
    asset = asset_result.scalar_one_or_none()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")

    query = select(AssetHolder).where(AssetHolder.asset_id == asset.id)
    count_query = select(func.count()).select_from(AssetHolder).where(AssetHolder.asset_id == asset.id)

    query = query.order_by(AssetHolder.balance.desc()).limit(limit).offset(offset)

    result = await db.execute(query)
    total_result = await db.execute(count_query)

    return HolderListResponse(
        items=result.scalars().all(),
        total=total_result.scalar_one(),
        limit=limit,
        offset=offset,
    )
