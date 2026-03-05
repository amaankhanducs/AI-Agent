"""Async database engine and session management using SQLModel + asyncpg."""

from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

from ai_agent.infrastructure.config import get_settings

settings = get_settings()

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.ENVIRONMENT == "development",
    future=True,
    pool_size=20,
    max_overflow=10,
    pool_pre_ping=True,
    pool_recycle=3600,
)

async_session_maker = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that provides an async database session.

    Yields a session that is automatically committed on success or
    rolled back on exception, and always closed afterward.

    Yields:
        An active AsyncSession bound to the configured engine.
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db() -> None:
    """Create all database tables on startup.

    Imports all models to ensure they're registered with SQLModel's
    metadata before creating tables. In production, use Alembic
    migrations instead.
    """
    from sqlmodel import SQLModel as _SQLModel

    import ai_agent.infrastructure.models  # noqa: F401 — register models

    async with engine.begin() as conn:
        await conn.run_sync(_SQLModel.metadata.create_all)
