# Ingestion Standards

## Architecture
- Ingestion runs as a standalone async worker (`app/ingestion/xrpl/worker.py`) — separate from the API process
- Chain-agnostic normalization in `app/ingestion/normalizer.py`; chain-specific logic in `app/ingestion/xrpl/`

## Classifier (`app/ingestion/classifier.py`)
- Regex rule-based — returns asset type string
- Add new rules as named patterns; keep rules ordered from most to least specific

## Normalizer (`app/ingestion/normalizer.py`)
- Handles XRPL currency decoding (`decode_xrpl_currency`) and trust line normalization (`normalize_xrpl_trust_line`)
- Must remain chain-agnostic — no XRPL-specific logic that cannot be abstracted

## XRPL Parser (`app/ingestion/xrpl/parser.py`)
- Functions: `parse_issuer`, `parse_payment`, `parse_trust_set`
- Return plain dicts or dataclasses — no DB interaction

## XRPL Indexer (`app/ingestion/xrpl/indexer.py`)
- Functions: `bootstrap_issuer`, `upsert_*`, `process_live_transaction`
- Uses PostgreSQL `INSERT ... ON CONFLICT` — Postgres only, never run against SQLite
- Keep upsert functions focused on a single table per call

## Seeding
- `scripts/seed_issuers.py` — manually seed known XRPL issuers
- `scripts/seed_mock_data.py` — populate dev DB with 1 chain, 8 issuers, 20 assets, holders + events
- After seeding flush Redis: `docker exec realstate-crypto-app-redis-1 redis-cli FLUSHALL`

## Phase status
- Phase 1 (XRPL): complete
- Phase 2 (Flare): stub only in `app/ingestion/flare/`
