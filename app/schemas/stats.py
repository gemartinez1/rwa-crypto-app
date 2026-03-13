from pydantic import BaseModel


class RankedAsset(BaseModel):
    asset_id: str
    symbol: str | None
    asset_name: str | None
    asset_type: str
    holder_count: int
    transfer_count_30d: int
    classification_score: int

    model_config = {"from_attributes": True}


class RankedIssuer(BaseModel):
    id: str
    display_name: str | None
    domain: str | None
    verified: bool
    asset_count: int
    total_holders: int


class RankingsResponse(BaseModel):
    top_assets: list[RankedAsset]
    top_issuers: list[RankedIssuer]
    fastest_growing: list[RankedAsset]
    most_active: list[RankedAsset]


class ChainStats(BaseModel):
    chain: str
    asset_count: int
    issuer_count: int
    total_holders: int
    total_transfers_30d: int


class MarketOverviewResponse(BaseModel):
    total_assets: int
    total_issuers: int
    total_holders: int
    total_transfers_30d: int
    by_chain: list[ChainStats]
    by_asset_type: dict[str, int]
