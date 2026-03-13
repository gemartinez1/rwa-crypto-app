# User Authentication — Login & Registration

## Context

The app is a read-only tokenized asset registry targeting developers and investors. Currently all API routes and the dashboard are fully public. We need email+password authentication so that access is controlled — both the API and the Next.js dashboard should require a valid login. Self-registration is supported (no admin-only) to allow developers and investors to sign up independently.

**Auth strategy:** JWT (HS256, 60-min TTL), token stored in localStorage (for API calls) and a client-set cookie (for Next.js middleware redirect guard). No refresh tokens in Phase 1.

## Tasks
1. Save spec docs
2. Backend: Dependencies + Config
3. Backend: User Model
4. Backend: Security Utils + UserService
5. Backend: Auth Endpoints
6. Backend: Protect Existing Routes + CORS
7. Frontend: Token Handling in api.ts
8. Frontend: Login + Register Pages
9. Frontend: Route Protection Middleware
10. Frontend: Navbar
11. Tests
