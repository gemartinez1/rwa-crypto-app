from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AssetResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    asset_id: str
    chain_id: int
    standard: str
    asset_name: str | None
    symbol: str | None
    issuer_id: UUID | None
    asset_type: str
    supply_current: Decimal | None
    supply_max: Decimal | None
    holder_count: int
    transfer_count_30d: int
    status: str
    classification_score: int
    last_indexed_at: datetime
    first_seen_at: datetime


class AssetListResponse(BaseModel):
    items: list[AssetResponse]
    total: int
    limit: int
    offset: int
