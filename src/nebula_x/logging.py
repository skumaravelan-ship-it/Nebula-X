"""Structured logging configuration using structlog.

Provides JSON output in production and colored console output in development.
Includes request-ID correlation for distributed tracing.
"""

from __future__ import annotations

import logging
import sys
from typing import TYPE_CHECKING

import structlog

if TYPE_CHECKING:
    from nebula_x.config import Settings


def setup_logging(settings: Settings | None = None) -> None:
    """Configure structlog and stdlib logging.

    Args:
        settings: Application settings. If None, uses defaults (DEBUG level, console output).
    """
    log_level = getattr(settings, "LOG_LEVEL", "DEBUG") if settings else "DEBUG"
    debug = getattr(settings, "DEBUG", True) if settings else True

    # Determine the numeric log level
    numeric_level = getattr(logging, log_level.upper(), logging.DEBUG)

    # Shared processors for both structlog and stdlib
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    if debug:
        # Development: colored console output for readability
        renderer: structlog.types.Processor = structlog.dev.ConsoleRenderer(
            colors=True,
        )
    else:
        # Production: JSON output for log aggregation (ELK, CloudWatch, etc.)
        renderer = structlog.processors.JSONRenderer()

    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Configure stdlib logging to use structlog formatting
    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(numeric_level)

    # Silence noisy third-party loggers
    for logger_name in ("uvicorn", "uvicorn.access", "sqlalchemy.engine"):
        third_party_logger = logging.getLogger(logger_name)
        third_party_logger.setLevel(logging.WARNING if not debug else logging.INFO)


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    """Get a bound structlog logger.

    Args:
        name: Logger name (typically __name__ of the calling module).

    Returns:
        A bound structlog logger instance.
    """
    return structlog.get_logger(name)
