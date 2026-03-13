# Database Standards

## Models (`app/db/models.py`)
- Use SQLAlchemy-native types only: `JSON`, `Uuid`, `DateTime(timezone=True)`, `Numeric(38, 18)`
- Never use Postgres-specific DDL types (`JSONB`, `UUID`, `TIMESTAMPTZ`) in model definitions — these break SQLite tests
- All timestamps default to `now_utc()` and are always stored in UTC
- UUID primary keys for domain entities (Asset, Issuer)
- Integer/BigInteger PKs for high-volume append tables (AssetHolder, AssetEvent, AssetMetric)
- Use `mapped_column` + `Mapped[T]` typed annotations — no legacy `Column()` style

## Migrations (Alembic)
- Postgres-only optimizations (JSONB casting, custom indexes) go in Alembic migrations, not model definitions
- Never modify existing migration files — always create a new one

## Queries
- Build all queries with SQLAlchemy `select()` — no raw SQL strings
- For aggregation across multiple tables, use separate subqueries — do not JOIN multiple aggregates in one query (causes cross-product row inflation)
- Use `scalar_one_or_none()` for single-row lookups, `scalars().all()` for lists

## Session
- Async sessions only via `app/db/session.py`
- Sessions are injected via `Depends(get_db)` in route handlers
- Never create sessions manually inside services — always accept `AsyncSession` as a parameter

## Indexer
- `app/ingestion/xrpl/indexer.py` uses PostgreSQL `INSERT ... ON CONFLICT` — Postgres only
- Do not run indexer upserts against SQLite
