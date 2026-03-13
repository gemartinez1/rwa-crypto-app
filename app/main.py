from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import router as v1_router
from app.cache.redis import close_redis
from app.db.session import engine
from app.db.models import Base


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: create tables if they don't exist (use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Shutdown: close Redis connection
    await close_redis()
    await engine.dispose()


app = FastAPI(
    title="RWA Crypto App",
    description="Index and query tokenized real-world assets across XRPL and Flare.",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(v1_router, prefix="/v1")


@app.get("/health", tags=["system"])
async def health():
    return {"status": "ok"}


@app.get("/", tags=["system"])
async def root():
    return {
        "name": "Tokenized Asset Registry API",
        "version": "0.1.0",
        "docs": "/docs",
    }
