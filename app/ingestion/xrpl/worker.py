"""
XRPL Worker — runs as a separate process.

Phases:
  1. Bootstrap: scan all known issuers from KNOWN_ISSUERS list.
  2. Live: subscribe to XRPL transaction stream and process in real-time.
"""

import asyncio
import logging

from sqlalchemy import select

from app.config import settings
from app.db.models import Chain
from app.db.session import AsyncSessionLocal
from app.ingestion.xrpl.client import XRPLClient
from app.ingestion.xrpl.indexer import (
    bootstrap_issuer,
    get_or_create_chain,
    process_live_transaction,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("xrpl_worker")

# Seed list of known XRPL tokenized asset issuers
# These are public addresses of known RWA / stablecoin issuers on XRPL mainnet
KNOWN_ISSUERS: list[str] = [
    "rHb9CJAWyB4rj91VRWn96DkukG4bwdtyTh",  # genesis account (test)
    # Add real production issuers here, e.g.:
    # "rN7n3473SaZBCG4dFL80RMPzCqFqSPGXzb",  # Ripple USD (RLUSD)
    # "rcoreNywaoz2ZCQ8Lg2EbSLnGuRBmun6D",   # coreum bridge
]

# Merge with any issuers configured via env
KNOWN_ISSUERS = list(set(KNOWN_ISSUERS + settings.xrpl_bootstrap_issuers))


async def bootstrap(client: XRPLClient) -> None:
    logger.info("Starting bootstrap for %d known issuer(s)", len(KNOWN_ISSUERS))
    for address in KNOWN_ISSUERS:
        async with AsyncSessionLocal() as db:
            await bootstrap_issuer(db, client, address)
    logger.info("Bootstrap complete")


async def live_subscribe(client: XRPLClient) -> None:
    logger.info("Starting live transaction subscription")
    async with AsyncSessionLocal() as db:
        chain = await get_or_create_chain(db)
        chain_id = chain.id
        await db.commit()

    async for tx in client.subscribe_transactions():
        async with AsyncSessionLocal() as db:
            await process_live_transaction(db, tx, chain_id)


async def main() -> None:
    client = XRPLClient(
        http_url=settings.xrpl_http_url,
        ws_url=settings.xrpl_ws_url,
    )

    # Test connectivity
    try:
        info = await client.server_info()
        logger.info(
            "Connected to XRPL node. Ledger: %s",
            info.get("info", {}).get("validated_ledger", {}).get("seq"),
        )
    except Exception as e:
        logger.error("Cannot connect to XRPL node: %s", e)
        return

    await bootstrap(client)

    # Run live subscription + periodic re-bootstrap concurrently
    async def periodic_rebootstrap():
        while True:
            await asyncio.sleep(settings.metrics_refresh_interval_seconds)
            logger.info("Running periodic re-bootstrap")
            await bootstrap(client)

    await asyncio.gather(
        live_subscribe(client),
        periodic_rebootstrap(),
    )


if __name__ == "__main__":
    asyncio.run(main())
