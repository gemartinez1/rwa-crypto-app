# Coding Style

## Python
- Python 3.14 — use modern syntax: `X | Y` unions, `match`, `type` aliases
- All I/O is async — never use blocking calls inside async functions
- Use `async/await` throughout; no sync DB or HTTP calls in route handlers or services
- Configuration via `app/config.py` (pydantic-settings); always read from `settings.*` — never hardcode URLs or secrets
- Do not commit `.env` files

## Structure
- Route handlers are thin: validate input → call service → return response
- Business logic lives in `app/services/` — not in route handlers
- One service class per domain entity, takes `AsyncSession` in `__init__`
- Helpers and utilities only when used in more than one place — no premature abstractions

## Naming
- Snake case for files, functions, variables
- PascalCase for classes and Pydantic schemas
- Suffix service classes with `Service` (e.g. `AssetService`)
- Suffix schema classes with `Response`, `Request`, or `Schema` as appropriate
