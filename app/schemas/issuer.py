from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class IssuerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    chain_id: int
    address: str
    display_name: str | None
    domain: str | None
    verified: bool
    created_at: datetime
    updated_at: datetime


class IssuerListResponse(BaseModel):
    items: list[IssuerResponse]
    total: int
    limit: int
    offset: int
