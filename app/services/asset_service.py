from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Asset, Chain


class AssetService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_assets(
        self,
        chain: str | None = None,
        asset_type: str | None = None,
        standard: str | None = None,
        status: str = "active",
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Asset], int]:
        query = select(Asset)
        count_query = select(func.count()).select_from(Asset)

        if status:
            query = query.where(Asset.status == status)
            count_query = count_query.where(Asset.status == status)

        if chain:
            query = query.join(Chain).where(Chain.name == chain)
            count_query = count_query.join(Chain).where(Chain.name == chain)

        if asset_type:
            query = query.where(Asset.asset_type == asset_type)
            count_query = count_query.where(Asset.asset_type == asset_type)

        if standard:
            query = query.where(Asset.standard == standard)
            count_query = count_query.where(Asset.standard == standard)

        query = query.order_by(Asset.last_indexed_at.desc()).limit(limit).offset(offset)

        result = await self.db.execute(query)
        total_result = await self.db.execute(count_query)

        return result.scalars().all(), total_result.scalar_one()

    async def get_by_asset_id(self, asset_id: str) -> Asset | None:
        result = await self.db.execute(select(Asset).where(Asset.asset_id == asset_id))
        return result.scalar_one_or_none()

    async def get_by_uuid(self, asset_uuid: UUID) -> Asset | None:
        result = await self.db.execute(select(Asset).where(Asset.id == asset_uuid))
        return result.scalar_one_or_none()
