# Testing Standards

## Setup
- Framework: `pytest` + `pytest-asyncio`
- Database: SQLite in-memory (`sqlite+aiosqlite:///:memory:`) — no external services needed
- Redis: mocked via `unittest.mock.AsyncMock`
- Run all tests: `.venv/bin/pytest tests/ -v` (target: all pass, no external services)

## Fixtures (`tests/conftest.py`)
- `test_engine` — session-scoped, creates all tables once
- `db_session` — function-scoped, rolls back after each test for isolation
- `client` — `httpx.AsyncClient` with `ASGITransport`, overrides `get_db` dependency

## Mocking Redis
- Always patch at the consumer's import site, not the source module
  - Correct: `patch("app.api.v1.stats.cache_get", new=AsyncMock(return_value=None))`
  - Wrong: `patch("app.cache.redis.cache_get", ...)`
- Patch both `cache_get` and `cache_set` in the `client` fixture

## Rules
- Tests must not require running Postgres, Redis, or XRPL node
- Indexer upsert tests (which use `ON CONFLICT`) require Postgres — use testcontainers or mock at the DB layer
- Each test is isolated — do not rely on state from other tests
- Use `pytest_asyncio` fixtures for all async setup/teardown
