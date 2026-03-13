from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.db.models import User
from app.schemas.asset import AssetListResponse, AssetResponse
from app.services.asset_service import AssetService

router = APIRouter(prefix="/assets", tags=["assets"])


@router.get("", response_model=AssetListResponse)
async def list_assets(
    chain: str | None = Query(None, description="Filter by chain name (e.g. xrpl)"),
    asset_type: str | None = Query(None, description="Filter by asset type"),
    standard: str | None = Query(None, description="Filter by token standard"),
    status: str = Query("active", description="Filter by status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = AssetService(db)
    items, total = await service.list_assets(
        chain=chain,
        asset_type=asset_type,
        standard=standard,
        status=status,
        limit=limit,
        offset=offset,
    )
    return AssetListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{asset_id}", response_model=AssetResponse)
async def get_asset(
    asset_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = AssetService(db)
    asset = await service.get_by_asset_id(asset_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    return asset
