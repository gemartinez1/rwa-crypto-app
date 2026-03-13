import logging
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Asset, AssetEvent, AssetHolder, Chain, Issuer
from app.ingestion.normalizer import normalize_xrpl_trust_line
from app.ingestion.xrpl.client import XRPLClient
from app.ingestion.xrpl.parser import parse_issuer, parse_transaction

logger = logging.getLogger(__name__)


async def get_or_create_chain(db: AsyncSession, name: str = "xrpl") -> Chain:
    result = await db.execute(select(Chain).where(Chain.name == name))
    chain = result.scalar_one_or_none()
    if not chain:
        chain = Chain(name=name, network="mainnet", rpc_url=None, active=True)
        db.add(chain)
        await db.flush()
    return chain


async def upsert_issuer(db: AsyncSession, chain_id: int, parsed: dict) -> Issuer:
    stmt = (
        insert(Issuer)
        .values(
            id=uuid.uuid4(),
            chain_id=chain_id,
            address=parsed["address"],
            domain=parsed.get("domain"),
            display_name=parsed.get("display_name"),
            verified=False,
            metadata_=parsed.get("metadata", {}),
        )
        .on_conflict_do_update(
            index_elements=["chain_id", "address"],
            set_={
                "domain": parsed.get("domain"),
                "metadata_": parsed.get("metadata", {}),
                "updated_at": datetime.now(timezone.utc),
            },
        )
        .returning(Issuer)
    )
    result = await db.execute(stmt)
    await db.flush()
    return result.scalar_one()


async def upsert_asset(db: AsyncSession, chain_id: int, issuer_id: uuid.UUID, normalized: dict) -> Asset:
    stmt = (
        insert(Asset)
        .values(
            id=uuid.uuid4(),
            asset_id=normalized["asset_id"],
            chain_id=chain_id,
            standard=normalized["standard"],
            asset_name=normalized.get("asset_name"),
            symbol=normalized.get("symbol"),
            issuer_id=issuer_id,
            asset_type=normalized.get("asset_type", "other"),
            metadata_=normalized.get("metadata", {}),
            supply_current=normalized.get("supply_current"),
            supply_max=normalized.get("supply_max"),
            classification_score=normalized.get("classification_score", 0),
            raw_data=normalized.get("raw_data", {}),
            status="active",
        )
        .on_conflict_do_update(
            index_elements=["asset_id"],
            set_={
                "supply_current": normalized.get("supply_current"),
                "asset_type": normalized.get("asset_type", "other"),
                "classification_score": normalized.get("classification_score", 0),
                "last_indexed_at": datetime.now(timezone.utc),
            },
        )
        .returning(Asset)
    )
    result = await db.execute(stmt)
    await db.flush()
    return result.scalar_one()


async def upsert_holders(
    db: AsyncSession, asset_id: uuid.UUID, trust_lines: list[dict]
) -> int:
    if not trust_lines:
        return 0

    for line in trust_lines:
        stmt = (
            insert(AssetHolder)
            .values(
                asset_id=asset_id,
                address=line["account"],
                balance=line.get("balance", "0"),
                snapshot_at=datetime.now(timezone.utc),
            )
            .on_conflict_do_update(
                index_elements=["asset_id", "address"],
                set_={
                    "balance": line.get("balance", "0"),
                    "snapshot_at": datetime.now(timezone.utc),
                },
            )
        )
        await db.execute(stmt)

    await db.flush()
    return len(trust_lines)


async def bootstrap_issuer(
    db: AsyncSession,
    client: XRPLClient,
    issuer_address: str,
) -> None:
    logger.info("Bootstrapping issuer: %s", issuer_address)

    chain = await get_or_create_chain(db)

    try:
        account_info = await client.account_info(issuer_address)
    except Exception as e:
        logger.warning("Could not fetch account_info for %s: %s", issuer_address, e)
        return

    parsed_issuer = parse_issuer(account_info)
    issuer = await upsert_issuer(db, chain.id, parsed_issuer)
    logger.info("Upserted issuer %s (id=%s)", issuer_address, issuer.id)

    try:
        balances = await client.gateway_balances(issuer_address)
    except Exception as e:
        logger.warning("Could not fetch gateway_balances for %s: %s", issuer_address, e)
        await db.commit()
        return

    obligations: dict = balances.get("obligations", {})
    logger.info("Found %d token(s) for issuer %s", len(obligations), issuer_address)

    for currency, supply_raw in obligations.items():
        normalized = normalize_xrpl_trust_line(parsed_issuer, currency, supply_raw)
        asset = await upsert_asset(db, chain.id, issuer.id, normalized)

        # Fetch trust lines (holders) for this specific currency
        try:
            all_lines = await client.get_all_trust_lines(issuer_address)
            # Filter lines for this currency
            currency_lines = [
                line for line in all_lines if line.get("currency") == currency
            ]
            holder_count = await upsert_holders(db, asset.id, currency_lines)

            # Update holder count on the asset
            asset.holder_count = holder_count
            asset.last_indexed_at = datetime.now(timezone.utc)
            db.add(asset)
        except Exception as e:
            logger.warning("Could not fetch trust lines for %s/%s: %s", issuer_address, currency, e)

    await db.commit()
    logger.info("Finished bootstrap for issuer %s", issuer_address)


async def process_live_transaction(
    db: AsyncSession, tx: dict, chain_id: int
) -> None:
    event = parse_transaction(tx)
    if not event:
        return

    asset_id_str = f"xrpl:{event['issuer']}:{event['currency']}"
    asset_result = await db.execute(select(Asset).where(Asset.asset_id == asset_id_str))
    asset = asset_result.scalar_one_or_none()

    if not asset:
        return  # Unknown asset — skip (bootstrap will catch it later)

    # Insert event (idempotent via unique constraint)
    stmt = (
        insert(AssetEvent)
        .values(
            asset_id=asset.id,
            chain_id=chain_id,
            tx_hash=event["tx_hash"],
            event_type=event["event_type"],
            from_address=event.get("from_address"),
            to_address=event.get("to_address"),
            amount=event.get("amount"),
            ledger_index=event.get("ledger_index"),
            occurred_at=event.get("occurred_at") or datetime.now(timezone.utc),
            raw_data=event.get("raw_data", {}),
        )
        .on_conflict_do_nothing(index_elements=["chain_id", "tx_hash", "event_type"])
    )
    await db.execute(stmt)
    await db.commit()
