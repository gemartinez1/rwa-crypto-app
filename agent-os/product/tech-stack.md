# Tech Stack

## Frontend

- **Next.js 16** (App Router) + TypeScript
- **Tailwind CSS** for styling (light theme)
- **Recharts** for data visualization
- **lucide-react** for icons

## Backend

- **Python 3.14** + **FastAPI**
- **SQLAlchemy** (async) + **asyncpg**
- **Alembic** for migrations
- **pydantic-settings** for configuration
- **Redis** for caching (TTL 60s)

## Database

- **PostgreSQL** (production)
- **SQLite** (tests only, via aiosqlite)

## Ingestion

- Custom async XRPL HTTP + WebSocket client
- Standalone worker process (`app/ingestion/xrpl/worker.py`)
- Regex-based asset classifier
- Chain-agnostic normalizer

## Infrastructure

- **Docker Compose** for local development (API, Postgres, Redis)
- Deployable as separate services: API + worker + frontend
