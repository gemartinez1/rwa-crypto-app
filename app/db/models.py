import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    JSON,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class Chain(Base):
    __tablename__ = "chains"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    network: Mapped[str] = mapped_column(String(32), nullable=False)
    rpc_url: Mapped[str | None] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True)

    issuers: Mapped[list["Issuer"]] = relationship(back_populates="chain")
    assets: Mapped[list["Asset"]] = relationship(back_populates="chain")


class Issuer(Base):
    __tablename__ = "issuers"
    __table_args__ = (UniqueConstraint("chain_id", "address"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    chain_id: Mapped[int] = mapped_column(Integer, ForeignKey("chains.id"), nullable=False)
    address: Mapped[str] = mapped_column(String(128), nullable=False)
    display_name: Mapped[str | None] = mapped_column(String(256))
    domain: Mapped[str | None] = mapped_column(String(256))
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    metadata_: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=now_utc, onupdate=now_utc
    )

    chain: Mapped["Chain"] = relationship(back_populates="issuers")
    assets: Mapped[list["Asset"]] = relationship(back_populates="issuer")


class Asset(Base):
    __tablename__ = "assets"
    __table_args__ = (
        CheckConstraint(
            "standard IN ('trust_line_token', 'mpt', 'erc20')", name="valid_standard"
        ),
        CheckConstraint(
            "status IN ('active', 'inactive', 'delisted')", name="valid_status"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    asset_id: Mapped[str] = mapped_column(String(256), unique=True, nullable=False)
    chain_id: Mapped[int] = mapped_column(Integer, ForeignKey("chains.id"), nullable=False)
    standard: Mapped[str] = mapped_column(String(32), nullable=False)
    asset_name: Mapped[str | None] = mapped_column(String(256))
    symbol: Mapped[str | None] = mapped_column(String(32))
    issuer_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("issuers.id"))
    asset_type: Mapped[str] = mapped_column(String(64), default="other")
    metadata_: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    supply_current: Mapped[float | None] = mapped_column(Numeric(38, 18))
    supply_max: Mapped[float | None] = mapped_column(Numeric(38, 18))
    holder_count: Mapped[int] = mapped_column(Integer, default=0)
    transfer_count_30d: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(String(16), default="active")
    classification_score: Mapped[int] = mapped_column(SmallInteger, default=0)
    raw_data: Mapped[dict] = mapped_column(JSON, default=dict)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
    last_indexed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    chain: Mapped["Chain"] = relationship(back_populates="assets")
    issuer: Mapped["Issuer | None"] = relationship(back_populates="assets")
    holders: Mapped[list["AssetHolder"]] = relationship(back_populates="asset")
    events: Mapped[list["AssetEvent"]] = relationship(back_populates="asset")
    metrics: Mapped[list["AssetMetric"]] = relationship(back_populates="asset")


class AssetHolder(Base):
    __tablename__ = "asset_holders"
    __table_args__ = (UniqueConstraint("asset_id", "address"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("assets.id"), nullable=False)
    address: Mapped[str] = mapped_column(String(128), nullable=False)
    balance: Mapped[float | None] = mapped_column(Numeric(38, 18))
    snapshot_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    asset: Mapped["Asset"] = relationship(back_populates="holders")


class AssetEvent(Base):
    __tablename__ = "asset_events"
    __table_args__ = (UniqueConstraint("chain_id", "tx_hash", "event_type"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    asset_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, ForeignKey("assets.id"))
    chain_id: Mapped[int] = mapped_column(Integer, ForeignKey("chains.id"), nullable=False)
    tx_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    event_type: Mapped[str | None] = mapped_column(String(32))
    from_address: Mapped[str | None] = mapped_column(String(128))
    to_address: Mapped[str | None] = mapped_column(String(128))
    amount: Mapped[float | None] = mapped_column(Numeric(38, 18))
    ledger_index: Mapped[int | None] = mapped_column(BigInteger)
    occurred_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    raw_data: Mapped[dict] = mapped_column(JSON, default=dict)

    asset: Mapped["Asset | None"] = relationship(back_populates="events")


class AssetMetric(Base):
    __tablename__ = "asset_metrics"
    __table_args__ = (UniqueConstraint("asset_id", "period", "computed_at"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    asset_id: Mapped[uuid.UUID] = mapped_column(Uuid, ForeignKey("assets.id"), nullable=False)
    period: Mapped[str] = mapped_column(String(8), nullable=False)
    transfer_count: Mapped[int] = mapped_column(Integer, default=0)
    unique_senders: Mapped[int] = mapped_column(Integer, default=0)
    volume: Mapped[float] = mapped_column(Numeric(38, 18), default=0)
    computed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

    asset: Mapped["Asset"] = relationship(back_populates="metrics")


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(256), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
