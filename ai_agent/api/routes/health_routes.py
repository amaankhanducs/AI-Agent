"""Health check route — system status endpoint."""

from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ai_agent.api.deps import get_session
from ai_agent.infrastructure.config import get_settings

router = APIRouter(tags=["health"])
settings = get_settings()


@router.get("/health")
async def health_check(
    session: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    """Check system health status with a real database ping."""
    db_status = "connected"
    try:
        await session.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"

    status = "healthy" if db_status == "connected" else "degraded"
    return {
        "status": status,
        "version": settings.APP_VERSION,
        "database": db_status,
    }
