from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Asset, AssetEvent, AssetHolder, Chain, Issuer
from app.schemas.stats import ChainStats, MarketOverviewResponse, RankedAsset, RankedIssuer, RankingsResponse


class StatsService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def market_overview(self) -> MarketOverviewResponse:
        # Total counts
        total_assets = await self.db.scalar(
            select(func.count()).select_from(Asset).where(Asset.status == "active")
        )
        total_issuers = await self.db.scalar(select(func.count()).select_from(Issuer))
        total_holders = await self.db.scalar(
            select(func.coalesce(func.sum(Asset.holder_count), 0))
            .where(Asset.status == "active")
        )
        total_transfers_30d = await self.db.scalar(
            select(func.coalesce(func.sum(Asset.transfer_count_30d), 0))
            .where(Asset.status == "active")
        )

        # By chain — use two separate subqueries to avoid cross-product
        asset_agg = (
            select(
                Asset.chain_id,
                func.count(Asset.id).label("asset_count"),
                func.coalesce(func.sum(Asset.holder_count), 0).label("total_holders"),
                func.coalesce(func.sum(Asset.transfer_count_30d), 0).label("total_transfers_30d"),
            )
            .where(Asset.status == "active")
            .group_by(Asset.chain_id)
            .subquery()
        )
        issuer_agg = (
            select(
                Issuer.chain_id,
                func.count(Issuer.id).label("issuer_count"),
            )
            .group_by(Issuer.chain_id)
            .subquery()
        )
        chain_rows = await self.db.execute(
            select(
                Chain.name,
                func.coalesce(asset_agg.c.asset_count, 0).label("asset_count"),
                func.coalesce(issuer_agg.c.issuer_count, 0).label("issuer_count"),
                func.coalesce(asset_agg.c.total_holders, 0).label("total_holders"),
                func.coalesce(asset_agg.c.total_transfers_30d, 0).label("total_transfers_30d"),
            )
            .outerjoin(asset_agg, asset_agg.c.chain_id == Chain.id)
            .outerjoin(issuer_agg, issuer_agg.c.chain_id == Chain.id)
            .where(Chain.active == True)
        )

        by_chain = [
            ChainStats(
                chain=row.name,
                asset_count=row.asset_count or 0,
                issuer_count=row.issuer_count or 0,
                total_holders=int(row.total_holders or 0),
                total_transfers_30d=int(row.total_transfers_30d or 0),
            )
            for row in chain_rows
        ]

        # By asset type
        type_rows = await self.db.execute(
            select(Asset.asset_type, func.count().label("cnt"))
            .where(Asset.status == "active")
            .group_by(Asset.asset_type)
        )
        by_asset_type = {row.asset_type: row.cnt for row in type_rows}

        return MarketOverviewResponse(
            total_assets=total_assets or 0,
            total_issuers=total_issuers or 0,
            total_holders=int(total_holders or 0),
            total_transfers_30d=int(total_transfers_30d or 0),
            by_chain=by_chain,
            by_asset_type=by_asset_type,
        )

    async def rankings(self, limit: int = 10) -> RankingsResponse:
        active = Asset.status == "active"

        # Top assets by holder count
        top_rows = await self.db.execute(
            select(Asset).where(active).order_by(Asset.holder_count.desc()).limit(limit)
        )
        top_assets = [RankedAsset.model_validate(a) for a in top_rows.scalars()]

        # Fastest growing: highest transfer_count_30d
        growing_rows = await self.db.execute(
            select(Asset).where(active).order_by(Asset.transfer_count_30d.desc()).limit(limit)
        )
        fastest_growing = [RankedAsset.model_validate(a) for a in growing_rows.scalars()]

        # Most active: transfers per holder (engagement rate)
        active_rows = await self.db.execute(
            select(Asset)
            .where(active, Asset.holder_count > 0)
            .order_by(
                (Asset.transfer_count_30d / Asset.holder_count).desc()
            )
            .limit(limit)
        )
        most_active = [RankedAsset.model_validate(a) for a in active_rows.scalars()]

        # Top issuers: by total holders across all their assets
        issuer_agg = await self.db.execute(
            select(
                Issuer.id,
                Issuer.display_name,
                Issuer.domain,
                Issuer.verified,
                func.count(Asset.id).label("asset_count"),
                func.coalesce(func.sum(Asset.holder_count), 0).label("total_holders"),
            )
            .outerjoin(Asset, Asset.issuer_id == Issuer.id)
            .group_by(Issuer.id, Issuer.display_name, Issuer.domain, Issuer.verified)
            .order_by(func.coalesce(func.sum(Asset.holder_count), 0).desc())
            .limit(limit)
        )
        top_issuers = [
            RankedIssuer(
                id=str(row.id),
                display_name=row.display_name,
                domain=row.domain,
                verified=row.verified,
                asset_count=row.asset_count,
                total_holders=int(row.total_holders),
            )
            for row in issuer_agg
        ]

        return RankingsResponse(
            top_assets=top_assets,
            top_issuers=top_issuers,
            fastest_growing=fastest_growing,
            most_active=most_active,
        )
