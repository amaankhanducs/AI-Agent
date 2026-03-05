"""Structured logging setup using structlog with JSON formatting."""

from __future__ import annotations

import logging
import sys

import structlog


def setup_logging(log_level: str = "INFO") -> None:
    """Configure structlog for structured JSON logging.

    Sets up structlog processors for timestamp injection, log level,
    caller info, and JSON rendering. Also configures the standard
    library logging to route through structlog.

    Args:
        log_level: Minimum log level string (DEBUG, INFO, WARNING, ERROR).
    """
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
        _mask_sensitive_data,
    ]

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            structlog.dev.ConsoleRenderer()
            if log_level == "DEBUG"
            else structlog.processors.JSONRenderer(),
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # Suppress noisy third-party loggers
    for noisy_logger in ("uvicorn.access", "httpx", "httpcore", "sqlalchemy.engine"):
        logging.getLogger(noisy_logger).setLevel(logging.WARNING)


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Get a structlog bound logger instance.

    Args:
        name: Optional logger name. Defaults to caller's module name.

    Returns:
        A configured structlog BoundLogger instance.
    """
    return structlog.get_logger(name)


# ── Sensitive data masking ───────────────────────────────────────────

SENSITIVE_KEYS = frozenset({
    "password",
    "hashed_password",
    "api_key",
    "secret_key",
    "token",
    "authorization",
    "encrypted_key",
    "openai_api_key",
    "aws_secret_key",
})


def _mask_sensitive_data(
    logger: structlog.types.WrappedLogger,
    method_name: str,
    event_dict: structlog.types.EventDict,
) -> structlog.types.EventDict:
    """Structlog processor that masks sensitive fields in log output.

    Replaces values of known-sensitive keys with '***MASKED***' to
    prevent credential leaks in log output.

    Args:
        logger: The wrapped logger instance.
        method_name: The log method being called.
        event_dict: The event dictionary to process.

    Returns:
        The event dictionary with sensitive values masked.
    """
    for key in event_dict:
        if key.lower() in SENSITIVE_KEYS:
            event_dict[key] = "***MASKED***"
    return event_dict
