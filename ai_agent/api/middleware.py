"""API middleware — global error handler and request logging."""

from __future__ import annotations

import time
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint

from ai_agent.domain.exceptions import (
    AppError,
    AuthenticationError,
    AuthorizationError,
    ConflictError,
    ExternalServiceError,
    NotFoundError,
    RateLimitError,
    ValidationError,
)
from ai_agent.infrastructure.logging import get_logger

logger = get_logger(__name__)

# Maps domain exception types to HTTP status codes
_EXCEPTION_STATUS_MAP: dict[type[AppError], int] = {
    NotFoundError: 404,
    AuthenticationError: 401,
    AuthorizationError: 403,
    ConflictError: 409,
    ValidationError: 422,
    ExternalServiceError: 502,
    RateLimitError: 429,
}


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Global middleware that catches domain exceptions and maps them to HTTP responses.

    All AppError subclasses are converted to structured JSON error responses
    with appropriate HTTP status codes. Unknown exceptions return 500.
    """

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> JSONResponse:
        """Process request and catch any domain exceptions.

        Args:
            request: Incoming HTTP request.
            call_next: Next middleware/handler in the chain.

        Returns:
            JSONResponse with error details or normal response.
        """
        try:
            response = await call_next(request)
            return response
        except AppError as exc:
            status_code = _EXCEPTION_STATUS_MAP.get(type(exc), 500)
            logger.warning(
                "domain_error",
                error_code=exc.code,
                error_message=exc.message,
                status_code=status_code,
                path=str(request.url.path),
            )
            return JSONResponse(
                status_code=status_code,
                content={
                    "error": {
                        "code": exc.code,
                        "message": exc.message,
                    }
                },
            )
        except Exception as exc:
            logger.error(
                "unhandled_error",
                error=str(exc),
                error_type=type(exc).__name__,
                path=str(request.url.path),
            )
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "code": "INTERNAL_ERROR",
                        "message": "An unexpected error occurred",
                    }
                },
            )


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware that logs every incoming request with timing and correlation ID."""

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> JSONResponse:
        """Log request details, add correlation ID, and record response time."""
        request_id = str(uuid.uuid4())[:8]
        start_time = time.monotonic()

        logger.info(
            "request_started",
            request_id=request_id,
            method=request.method,
            path=str(request.url.path),
            client=request.client.host if request.client else "unknown",
        )

        try:
            response = await call_next(request)
        except Exception:
            duration_ms = round((time.monotonic() - start_time) * 1000, 2)
            logger.error(
                "request_failed",
                request_id=request_id,
                method=request.method,
                path=str(request.url.path),
                duration_ms=duration_ms,
            )
            raise

        duration_ms = round((time.monotonic() - start_time) * 1000, 2)
        response.headers["X-Request-ID"] = request_id

        logger.info(
            "request_completed",
            request_id=request_id,
            method=request.method,
            path=str(request.url.path),
            status_code=response.status_code,
            duration_ms=duration_ms,
        )

        return response
