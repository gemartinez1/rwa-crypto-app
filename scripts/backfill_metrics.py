"""
Recompute 30d transfer metrics for all active assets.
Run: python -m scripts.backfill_metrics
"""

import asyncio
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select, update

from app.db.models import Asset, AssetEvent
from app.db.session import AsyncSessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def backfill():
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    async with AsyncSessionLocal() as db:
        assets_result = await db.execute(select(Asset).where(Asset.status == "active"))
        assets = assets_result.scalars().all()
        logger.info("Backfilling metrics for %d assets", len(assets))

        for asset in assets:
            count_result = await db.execute(
                select(func.count())
                .select_from(AssetEvent)
                .where(
                    AssetEvent.asset_id == asset.id,
                    AssetEvent.event_type == "transfer",
                    AssetEvent.occurred_at >= cutoff,
                )
            )
            transfer_count = count_result.scalar_one()

            await db.execute(
                update(Asset)
                .where(Asset.id == asset.id)
                .values(transfer_count_30d=transfer_count)
            )

        await db.commit()
        logger.info("Backfill complete")


if __name__ == "__main__":
    asyncio.run(backfill())
