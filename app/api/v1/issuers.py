from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.db.models import User
from app.schemas.issuer import IssuerListResponse, IssuerResponse
from app.services.issuer_service import IssuerService

router = APIRouter(prefix="/issuers", tags=["issuers"])


@router.get("", response_model=IssuerListResponse)
async def list_issuers(
    chain: str | None = Query(None),
    verified: bool | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = IssuerService(db)
    items, total = await service.list_issuers(
        chain=chain, verified=verified, limit=limit, offset=offset
    )
    return IssuerListResponse(items=items, total=total, limit=limit, offset=offset)


@router.get("/{issuer_id}", response_model=IssuerResponse)
async def get_issuer(
    issuer_id: UUID,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    service = IssuerService(db)
    issuer = await service.get_by_uuid(issuer_id)
    if not issuer:
        raise HTTPException(status_code=404, detail="Issuer not found")
    return issuer
