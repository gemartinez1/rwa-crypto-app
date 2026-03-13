from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ActivityEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: UUID | None
    tx_hash: str
    event_type: str | None
    from_address: str | None
    to_address: str | None
    amount: Decimal | None
    ledger_index: int | None
    occurred_at: datetime | None


class ActivityListResponse(BaseModel):
    items: list[ActivityEventResponse]
    total: int
    limit: int
    offset: int
