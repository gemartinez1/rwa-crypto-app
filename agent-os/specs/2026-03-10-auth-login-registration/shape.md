# Auth Shape Decisions

- JWT HS256, 60-min TTL — no refresh tokens in Phase 1
- Token stored in localStorage (for API Authorization header) AND document.cookie (for Next.js middleware)
- Cookie: `access_token=<token>; path=/; SameSite=Lax` — NOT HttpOnly (must be JS-readable)
- Self-registration supported (no admin-only sign-up)
- All API routes protected (requires valid Bearer token)
- No roles/permissions — all authenticated users have identical access
- `sub` claim = str(user.id) (UUID) — stable even if email changes
- Public paths: /auth/login, /auth/register
- 401 on bad/missing token everywhere else
