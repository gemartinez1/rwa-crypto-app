from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.cache.redis import cache_get, cache_set
from app.db.models import User
from app.schemas.stats import MarketOverviewResponse, RankingsResponse
from app.services.stats_service import StatsService

router = APIRouter(prefix="/stats", tags=["stats"])

OVERVIEW_CACHE_KEY = "stats:market_overview"
OVERVIEW_CACHE_TTL = 60  # seconds


@router.get("/market-overview", response_model=MarketOverviewResponse)
async def market_overview(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    cached = await cache_get(OVERVIEW_CACHE_KEY)
    if cached:
        return MarketOverviewResponse(**cached)

    service = StatsService(db)
    overview = await service.market_overview()

    await cache_set(OVERVIEW_CACHE_KEY, overview.model_dump(), ttl=OVERVIEW_CACHE_TTL)
    return overview


RANKINGS_CACHE_KEY = "stats:rankings"


@router.get("/rankings", response_model=RankingsResponse)
async def rankings(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    cached = await cache_get(RANKINGS_CACHE_KEY)
    if cached:
        return RankingsResponse(**cached)

    service = StatsService(db)
    result = await service.rankings()

    await cache_set(RANKINGS_CACHE_KEY, result.model_dump(), ttl=OVERVIEW_CACHE_TTL)
    return result
