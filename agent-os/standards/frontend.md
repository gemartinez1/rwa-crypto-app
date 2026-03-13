# Frontend Standards

## Stack
- Next.js 16 + TypeScript + Tailwind CSS + Recharts + lucide-react
- All backend calls go through `frontend/lib/api.ts` — no direct fetch calls in components

## Structure
- Pages: `frontend/app/` (Next.js App Router)
  - `/` → overview
  - `/assets` → list with filters
  - `/assets/[asset_id]` → detail
  - `/issuers` → list
  - `/issuers/[issuer_id]` → detail
- Shared components: `frontend/components/` (Badge, StatCard, Navbar, Pagination)

## Styling
- Tailwind utility classes only — no custom CSS unless unavoidable
- Light theme only: page background `#f8fafc`, cards use `bg-white border border-gray-200 rounded-xl`
- No dark mode support
- Icons from `lucide-react` only

## API integration
- Base URL from `NEXT_PUBLIC_API_URL` env var (`frontend/.env.local`)
- Default: `http://localhost:8000/v1`
- Handle API errors gracefully — show fallback UI, not raw error messages

## Environment
- `frontend/.env.local` — not committed
- Build: `npm run build` inside `frontend/`
- Dev: `npm run dev` inside `frontend/`
