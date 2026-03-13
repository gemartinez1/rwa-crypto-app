from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class HolderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: UUID
    address: str
    balance: Decimal | None
    snapshot_at: datetime


class HolderListResponse(BaseModel):
    items: list[HolderResponse]
    total: int
    limit: int
    offset: int
