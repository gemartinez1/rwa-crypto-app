# API Standards

## Routing
- All routes live under `/v1/` prefix
- Router files in `app/api/v1/` — one file per resource (assets, issuers, holders, activity, stats)
- Register routers in `app/main.py` lifespan

## Endpoints
- List endpoints must support `limit` (max 200, default 50) and `offset` (default 0) query params
- Return `HTTPException(status_code=404, detail="<Entity> not found")` for missing resources
- Response models defined in `app/schemas/` using Pydantic — always set `response_model=` on routes

## Caching
- Use `cache_get` / `cache_set` from `app/cache/redis.py` — do not call Redis directly in routes
- Default TTL: 60 seconds
- Import cache helpers at module level (required for correct test mock patching)
- Patch target in tests: `app.api.v1.<module>.cache_get` — NOT `app.cache.redis.cache_get`

## Error handling
- Use FastAPI `HTTPException` — do not raise raw exceptions from route handlers
- 404 for missing resources, 422 handled automatically by Pydantic validation
