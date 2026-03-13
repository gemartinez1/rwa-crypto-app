"""
Seed realistic mock data for development / UI work.
Run: python -m scripts.seed_mock_data

Populates:
  - 1 chain (xrpl)
  - 8 issuers
  - 20 assets (real estate, treasury, stablecoin, commodity, fund)
  - holders + events per asset
"""

import asyncio
import random
import uuid
from datetime import datetime, timedelta, timezone

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password
from app.db.models import Asset, AssetEvent, AssetHolder, Chain, Issuer, User
from app.db.session import AsyncSessionLocal

random.seed(42)


def rnd_xrpl_address() -> str:
    chars = "rpshnaf39wBUDNEGHJKLM4PQRST7VWXYZ2bcdeCg65jkm8oFqi1tuvAxyz"
    return "r" + "".join(random.choices(chars, k=33))


def days_ago(n: int) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=n)


ISSUERS = [
    {
        "address": rnd_xrpl_address(),
        "display_name": "Tangible Real Estate",
        "domain": "tangible.re",
        "verified": True,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "PropChain Finance",
        "domain": "propchain.finance",
        "verified": True,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "US Treasury Tokenized",
        "domain": "ustreasury.token",
        "verified": True,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "GoldVault Inc",
        "domain": "goldvault.io",
        "verified": False,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "Stable Finance",
        "domain": "stablefinance.xyz",
        "verified": True,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "Harbor Fund",
        "domain": "harborfund.io",
        "verified": False,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "Meridian Assets",
        "domain": "meridianassets.com",
        "verified": True,
    },
    {
        "address": rnd_xrpl_address(),
        "display_name": "Apex Commodity",
        "domain": "apexcommodity.io",
        "verified": False,
    },
]

ASSETS = [
    # Real estate
    {
        "symbol": "MIAMI1",
        "asset_name": "Miami Beach Residential Fund",
        "asset_type": "real_estate",
        "standard": "trust_line_token",
        "supply_current": 10_000_000,
        "supply_max": 10_000_000,
        "holder_count": 1_240,
        "transfer_count_30d": 4_312,
        "issuer_idx": 0,
        "classification_score": 82,
    },
    {
        "symbol": "NYCRE",
        "asset_name": "NYC Commercial Real Estate",
        "asset_type": "real_estate",
        "standard": "trust_line_token",
        "supply_current": 25_000_000,
        "supply_max": 25_000_000,
        "holder_count": 3_102,
        "transfer_count_30d": 9_871,
        "issuer_idx": 0,
        "classification_score": 80,
    },
    {
        "symbol": "REIT1",
        "asset_name": "PropChain REIT Token",
        "asset_type": "real_estate",
        "standard": "trust_line_token",
        "supply_current": 5_000_000,
        "supply_max": 8_000_000,
        "holder_count": 892,
        "transfer_count_30d": 2_100,
        "issuer_idx": 1,
        "classification_score": 75,
    },
    {
        "symbol": "LARE",
        "asset_name": "Los Angeles Real Estate Index",
        "asset_type": "real_estate",
        "standard": "mpt",
        "supply_current": 15_000_000,
        "supply_max": 20_000_000,
        "holder_count": 2_450,
        "transfer_count_30d": 6_200,
        "issuer_idx": 1,
        "classification_score": 78,
    },
    # Treasury
    {
        "symbol": "TBILL3",
        "asset_name": "3-Month US Treasury Bill",
        "asset_type": "treasury",
        "standard": "trust_line_token",
        "supply_current": 50_000_000,
        "supply_max": 100_000_000,
        "holder_count": 8_901,
        "transfer_count_30d": 31_200,
        "issuer_idx": 2,
        "classification_score": 90,
    },
    {
        "symbol": "TBILL6",
        "asset_name": "6-Month US Treasury Bill",
        "asset_type": "treasury",
        "standard": "trust_line_token",
        "supply_current": 30_000_000,
        "supply_max": 75_000_000,
        "holder_count": 5_430,
        "transfer_count_30d": 18_700,
        "issuer_idx": 2,
        "classification_score": 88,
    },
    {
        "symbol": "GOVB",
        "asset_name": "Meridian Government Bond",
        "asset_type": "treasury",
        "standard": "mpt",
        "supply_current": 20_000_000,
        "supply_max": 50_000_000,
        "holder_count": 3_200,
        "transfer_count_30d": 8_400,
        "issuer_idx": 6,
        "classification_score": 83,
    },
    # Stablecoins
    {
        "symbol": "USDX",
        "asset_name": "USDX Stablecoin",
        "asset_type": "stablecoin",
        "standard": "trust_line_token",
        "supply_current": 200_000_000,
        "supply_max": None,
        "holder_count": 42_000,
        "transfer_count_30d": 180_000,
        "issuer_idx": 4,
        "classification_score": 92,
    },
    {
        "symbol": "EURX",
        "asset_name": "EURX Euro Stablecoin",
        "asset_type": "stablecoin",
        "standard": "trust_line_token",
        "supply_current": 85_000_000,
        "supply_max": None,
        "holder_count": 18_300,
        "transfer_count_30d": 72_000,
        "issuer_idx": 4,
        "classification_score": 90,
    },
    # Commodities
    {
        "symbol": "GOLDX",
        "asset_name": "GoldVault Gold Token",
        "asset_type": "commodity",
        "standard": "trust_line_token",
        "supply_current": 12_500,
        "supply_max": 50_000,
        "holder_count": 3_780,
        "transfer_count_30d": 14_200,
        "issuer_idx": 3,
        "classification_score": 85,
    },
    {
        "symbol": "SLVR",
        "asset_name": "Apex Silver Token",
        "asset_type": "commodity",
        "standard": "trust_line_token",
        "supply_current": 500_000,
        "supply_max": 1_000_000,
        "holder_count": 2_100,
        "transfer_count_30d": 7_800,
        "issuer_idx": 7,
        "classification_score": 80,
    },
    {
        "symbol": "OILX",
        "asset_name": "Apex Crude Oil Token",
        "asset_type": "commodity",
        "standard": "mpt",
        "supply_current": 250_000,
        "supply_max": 500_000,
        "holder_count": 980,
        "transfer_count_30d": 3_400,
        "issuer_idx": 7,
        "classification_score": 76,
    },
    # Funds
    {
        "symbol": "HBR1",
        "asset_name": "Harbor Diversified Fund I",
        "asset_type": "fund",
        "standard": "trust_line_token",
        "supply_current": 8_000_000,
        "supply_max": 10_000_000,
        "holder_count": 1_540,
        "transfer_count_30d": 3_900,
        "issuer_idx": 5,
        "classification_score": 72,
    },
    {
        "symbol": "MRIDX",
        "asset_name": "Meridian Index Fund",
        "asset_type": "fund",
        "standard": "trust_line_token",
        "supply_current": 35_000_000,
        "supply_max": 50_000_000,
        "holder_count": 6_800,
        "transfer_count_30d": 22_000,
        "issuer_idx": 6,
        "classification_score": 74,
    },
    # Other / borderline
    {
        "symbol": "PRPX",
        "asset_name": "PropChain Utility Token",
        "asset_type": "other",
        "standard": "trust_line_token",
        "supply_current": 100_000_000,
        "supply_max": 100_000_000,
        "holder_count": 12_000,
        "transfer_count_30d": 55_000,
        "issuer_idx": 1,
        "classification_score": 35,
    },
    {
        "symbol": "REIB",
        "asset_name": "Real Estate Income Bond",
        "asset_type": "real_estate",
        "standard": "mpt",
        "supply_current": 7_500_000,
        "supply_max": 10_000_000,
        "holder_count": 1_100,
        "transfer_count_30d": 2_800,
        "issuer_idx": 0,
        "classification_score": 78,
    },
    {
        "symbol": "PLAT",
        "asset_name": "Platinum Reserve Token",
        "asset_type": "commodity",
        "standard": "trust_line_token",
        "supply_current": 75_000,
        "supply_max": 200_000,
        "holder_count": 640,
        "transfer_count_30d": 1_200,
        "issuer_idx": 3,
        "classification_score": 79,
    },
    {
        "symbol": "TBOND",
        "asset_name": "10-Year Treasury Bond Token",
        "asset_type": "treasury",
        "standard": "mpt",
        "supply_current": 40_000_000,
        "supply_max": 100_000_000,
        "holder_count": 7_200,
        "transfer_count_30d": 24_000,
        "issuer_idx": 2,
        "classification_score": 91,
    },
    {
        "symbol": "SFUND",
        "asset_name": "Stable Yield Fund",
        "asset_type": "fund",
        "standard": "trust_line_token",
        "supply_current": 18_000_000,
        "supply_max": 25_000_000,
        "holder_count": 4_200,
        "transfer_count_30d": 11_000,
        "issuer_idx": 4,
        "classification_score": 70,
    },
    {
        "symbol": "DXRE",
        "asset_name": "Dubai Real Estate Index",
        "asset_type": "real_estate",
        "standard": "mpt",
        "supply_current": 9_000_000,
        "supply_max": 12_000_000,
        "holder_count": 1_800,
        "transfer_count_30d": 5_100,
        "issuer_idx": 6,
        "classification_score": 80,
    },
]

EVENT_TYPES = ["transfer", "trust_set"]


async def seed(db: AsyncSession) -> None:
    # Clear existing data
    for table in ["asset_metrics", "asset_events", "asset_holders", "assets", "issuers", "chains", "users"]:
        await db.execute(text(f"DELETE FROM {table}"))
    await db.commit()

    # Test user
    test_user = User(
        email="test@example.com",
        hashed_password=hash_password("password123"),
    )
    db.add(test_user)
    await db.flush()

    # Chain
    chain = Chain(name="xrpl", network="mainnet", rpc_url="https://s1.ripple.com:51234", active=True)
    db.add(chain)
    await db.flush()

    # Issuers
    issuer_objs: list[Issuer] = []
    for data in ISSUERS:
        issuer = Issuer(
            id=uuid.uuid4(),
            chain_id=chain.id,
            address=data["address"],
            display_name=data["display_name"],
            domain=data["domain"],
            verified=data["verified"],
            metadata_={"source": "mock"},
            created_at=days_ago(random.randint(60, 365)),
            updated_at=days_ago(random.randint(1, 30)),
        )
        db.add(issuer)
        issuer_objs.append(issuer)
    await db.flush()

    # Assets + holders + events
    for data in ASSETS:
        issuer = issuer_objs[data["issuer_idx"]]
        currency = data["symbol"]
        asset_id = f"xrpl:{issuer.address}:{currency}"

        asset = Asset(
            id=uuid.uuid4(),
            asset_id=asset_id,
            chain_id=chain.id,
            standard=data["standard"],
            asset_name=data["asset_name"],
            symbol=data["symbol"],
            issuer_id=issuer.id,
            asset_type=data["asset_type"],
            metadata_={"domain": issuer.domain, "currency_raw": currency},
            supply_current=data["supply_current"],
            supply_max=data.get("supply_max"),
            holder_count=data["holder_count"],
            transfer_count_30d=data["transfer_count_30d"],
            classification_score=data["classification_score"],
            status="active",
            raw_data={"currency": currency, "mock": True},
            first_seen_at=days_ago(random.randint(30, 200)),
            last_indexed_at=days_ago(random.randint(0, 2)),
        )
        db.add(asset)
        await db.flush()

        # Top 10 holders
        for _ in range(min(10, data["holder_count"])):
            balance = round(random.uniform(100, data["supply_current"] * 0.05), 4)
            holder = AssetHolder(
                asset_id=asset.id,
                address=rnd_xrpl_address(),
                balance=balance,
                snapshot_at=days_ago(random.randint(0, 3)),
            )
            db.add(holder)

        # Last 30 events
        for i in range(30):
            event = AssetEvent(
                asset_id=asset.id,
                chain_id=chain.id,
                tx_hash=uuid.uuid4().hex.upper(),
                event_type=random.choice(EVENT_TYPES),
                from_address=rnd_xrpl_address(),
                to_address=rnd_xrpl_address(),
                amount=round(random.uniform(10, 50_000), 4),
                ledger_index=90_000_000 + random.randint(0, 500_000),
                occurred_at=days_ago(random.uniform(0, 30)),
                raw_data={"mock": True},
            )
            db.add(event)

    await db.commit()
    print(f"Seeded: 1 chain, {len(ISSUERS)} issuers, {len(ASSETS)} assets")
    print("Each asset has 10 holders and 30 events.")
    print("Test user: test@example.com / password123")


async def main() -> None:
    async with AsyncSessionLocal() as db:
        await seed(db)


if __name__ == "__main__":
    asyncio.run(main())
