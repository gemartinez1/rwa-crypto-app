from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Chain, Issuer


class IssuerService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_issuers(
        self,
        chain: str | None = None,
        verified: bool | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Issuer], int]:
        query = select(Issuer)
        count_query = select(func.count()).select_from(Issuer)

        if chain:
            query = query.join(Chain).where(Chain.name == chain)
            count_query = count_query.join(Chain).where(Chain.name == chain)

        if verified is not None:
            query = query.where(Issuer.verified == verified)
            count_query = count_query.where(Issuer.verified == verified)

        query = query.order_by(Issuer.created_at.desc()).limit(limit).offset(offset)

        result = await self.db.execute(query)
        total_result = await self.db.execute(count_query)

        return result.scalars().all(), total_result.scalar_one()

    async def get_by_uuid(self, issuer_uuid: UUID) -> Issuer | None:
        result = await self.db.execute(select(Issuer).where(Issuer.id == issuer_uuid))
        return result.scalar_one_or_none()
