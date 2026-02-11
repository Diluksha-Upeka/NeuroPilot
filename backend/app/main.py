"""
NeuroPilot – Application entry-point.

Responsible ONLY for:
  • Creating the FastAPI app
  • Wiring middleware / CORS
  • Registering routers
  • Lifecycle hooks (DB init)
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router as task_router
from app.config import settings
from app.services.database import engine, Base


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create tables on startup (dev convenience). Use Alembic in prod."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    await engine.dispose()


app = FastAPI(
    title="NeuroPilot",
    description="Autonomous Multi-Tool AI Agent",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(task_router, prefix="/api")


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "service": "neuropilot"}
