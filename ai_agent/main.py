"""FastAPI application entry point — app factory with lifespan management."""

from __future__ import annotations

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_agent.api.middleware import ErrorHandlerMiddleware, RequestLoggingMiddleware
from ai_agent.api.routes import (
    agent_routes,
    document_routes,
    health_routes,
    mcp_routes,
    message_routes,
    session_routes,
    stats_routes,
    user_routes,
)
from ai_agent.infrastructure.config import get_settings
from ai_agent.infrastructure.database import init_db
from ai_agent.infrastructure.logging import setup_logging

settings = get_settings()


@asynccontextmanager
async def lifespan(application: FastAPI) -> AsyncIterator[None]:
    """Application lifespan manager for startup and shutdown events.

    On startup:
        - Configures structured logging
        - Creates database tables (dev mode, use Alembic in prod)

    On shutdown:
        - Cleanup resources

    Args:
        application: The FastAPI application instance.

    Yields:
        None during application lifetime.
    """
    # Startup
    setup_logging(settings.LOG_LEVEL)

    from ai_agent.infrastructure.logging import get_logger
    startup_logger = get_logger("startup")
    startup_logger.info(
        "application_starting",
        environment=settings.ENVIRONMENT,
        version=settings.APP_VERSION,
    )

    await init_db()
    startup_logger.info("database_initialized")

    yield

    # Shutdown
    startup_logger.info("application_shutting_down")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        Fully configured FastAPI instance with all routes and middleware.
    """
    application = FastAPI(
        title="AI Agent Platform",
        description="Production-ready multi-tenant AI chatbot system with RAG",
        version=settings.APP_VERSION,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # ── CORS Middleware ──────────────────────────────────────────
    application.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Custom Middleware ────────────────────────────────────────
    # Starlette processes middleware LIFO: last added = outermost (runs first).
    # ErrorHandlerMiddleware added first → innermost → catches route errors.
    # RequestLoggingMiddleware added second → outermost → logs all requests.
    application.add_middleware(ErrorHandlerMiddleware)
    application.add_middleware(RequestLoggingMiddleware)

    # ── Routes (all under /api/v1) ──────────────────────────────
    api_prefix = "/api/v1"
    application.include_router(health_routes.router, prefix=api_prefix)
    application.include_router(user_routes.router, prefix=api_prefix)
    application.include_router(agent_routes.router, prefix=api_prefix)
    application.include_router(session_routes.router, prefix=api_prefix)
    application.include_router(message_routes.router, prefix=api_prefix)
    application.include_router(document_routes.router, prefix=api_prefix)
    application.include_router(stats_routes.router, prefix=api_prefix)
    application.include_router(mcp_routes.router, prefix=api_prefix)

    return application


app = create_app()
