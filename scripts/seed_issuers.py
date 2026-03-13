"""
Seed known XRPL tokenized asset issuers into the database.
Run: python -m scripts.seed_issuers
"""

import asyncio
import logging

from app.config import settings
from app.db.session import AsyncSessionLocal
from app.ingestion.xrpl.client import XRPLClient
from app.ingestion.xrpl.indexer import bootstrap_issuer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Known mainnet issuers of tokenized real-world assets on XRPL
# Add or remove based on your research
ISSUERS = [
    # Stablecoins
    # "rN7n3473SaZBCG4dFL80RMPzCqFqSPGXzb",  # Ripple RLUSD
    # "rcoreNywaoz2ZCQ8Lg2EbSLnGuRBmun6D",   # Coreum bridge
    # "rhub8VRN55s94qWKDv6jmDy1pUykJzF3wq",  # Bitstamp USD

    # Add real RWA issuers as you discover them
]


async def main():
    if not ISSUERS:
        logger.warning("No issuers configured. Edit scripts/seed_issuers.py to add issuers.")
        return

    client = XRPLClient(
        http_url=settings.xrpl_http_url,
        ws_url=settings.xrpl_ws_url,
    )
    for address in ISSUERS:
        async with AsyncSessionLocal() as db:
            await bootstrap_issuer(db, client, address)
        logger.info("Seeded: %s", address)


if __name__ == "__main__":
    asyncio.run(main())
