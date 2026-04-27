"""Custom exception hierarchy and FastAPI global exception handlers.

All domain exceptions extend NebulaXError, which carries an HTTP status code,
error code string, and human-readable detail message. Global handlers convert
these into structured JSON error responses.
"""

from __future__ import annotations

from typing import Any

import structlog
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import ORJSONResponse
from starlette import status

logger = structlog.get_logger(__name__)


# =============================================================================
# Exception Hierarchy
# =============================================================================


class NebulaXError(Exception):
    """Base exception for all Nebula-X domain errors.

    Attributes:
        detail: Human-readable error description.
        error_code: Machine-readable error code (e.g., "RESOURCE_NOT_FOUND").
        status_code: HTTP status code to return.
        extra: Optional additional context for logging.
    """

    def __init__(
        self,
        detail: str = "An unexpected error occurred",
        error_code: str = "INTERNAL_ERROR",
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        extra: dict[str, Any] | None = None,
    ) -> None:
        self.detail = detail
        self.error_code = error_code
        self.status_code = status_code
        self.extra = extra or {}
        super().__init__(self.detail)


class NotFoundError(NebulaXError):
    """Raised when a requested resource does not exist."""

    def __init__(
        self,
        detail: str = "Resource not found",
        resource_type: str | None = None,
        resource_id: str | None = None,
    ) -> None:
        extra: dict[str, Any] = {}
        if resource_type:
            extra["resource_type"] = resource_type
        if resource_id:
            extra["resource_id"] = resource_id
        super().__init__(
            detail=detail,
            error_code="RESOURCE_NOT_FOUND",
            status_code=status.HTTP_404_NOT_FOUND,
            extra=extra,
        )


class ConflictError(NebulaXError):
    """Raised when an operation conflicts with existing state (e.g., duplicate)."""

    def __init__(
        self,
        detail: str = "Resource already exists",
        conflict_field: str | None = None,
    ) -> None:
        extra: dict[str, Any] = {}
        if conflict_field:
            extra["conflict_field"] = conflict_field
        super().__init__(
            detail=detail,
            error_code="RESOURCE_CONFLICT",
            status_code=status.HTTP_409_CONFLICT,
            extra=extra,
        )


class ValidationError(NebulaXError):
    """Raised when business-level validation fails (beyond Pydantic schema validation)."""

    def __init__(
        self,
        detail: str = "Validation failed",
        field: str | None = None,
    ) -> None:
        extra: dict[str, Any] = {}
        if field:
            extra["field"] = field
        super().__init__(
            detail=detail,
            error_code="VALIDATION_ERROR",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            extra=extra,
        )


class ServiceUnavailableError(NebulaXError):
    """Raised when an external service dependency is unavailable."""

    def __init__(
        self,
        detail: str = "Service temporarily unavailable",
        service_name: str | None = None,
    ) -> None:
        extra: dict[str, Any] = {}
        if service_name:
            extra["service_name"] = service_name
        super().__init__(
            detail=detail,
            error_code="SERVICE_UNAVAILABLE",
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            extra=extra,
        )


# =============================================================================
# Global Exception Handlers
# =============================================================================


def _build_error_body(error_code: str, detail: str, status_code: int) -> dict[str, Any]:
    """Build a consistent error response body."""
    from datetime import datetime, timezone

    return {
        "error_code": error_code,
        "detail": detail,
        "status_code": status_code,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


async def nebula_x_error_handler(request: Request, exc: NebulaXError) -> ORJSONResponse:
    """Handle all NebulaXError subclasses."""
    logger.warning(
        "domain_error",
        error_code=exc.error_code,
        detail=exc.detail,
        status_code=exc.status_code,
        path=str(request.url),
        method=request.method,
        **exc.extra,
    )
    return ORJSONResponse(
        status_code=exc.status_code,
        content=_build_error_body(exc.error_code, exc.detail, exc.status_code),
    )


async def validation_error_handler(request: Request, exc: RequestValidationError) -> ORJSONResponse:
    """Handle Pydantic/FastAPI request validation errors."""
    logger.warning(
        "validation_error",
        detail=str(exc.errors()),
        path=str(request.url),
        method=request.method,
    )
    return ORJSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=_build_error_body(
            error_code="VALIDATION_ERROR",
            detail="Request validation failed",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )
        | {"errors": exc.errors()},
    )


async def unhandled_error_handler(request: Request, exc: Exception) -> ORJSONResponse:
    """Catch-all handler for unexpected exceptions."""
    logger.exception(
        "unhandled_error",
        error_type=type(exc).__name__,
        detail=str(exc),
        path=str(request.url),
        method=request.method,
    )
    return ORJSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_build_error_body(
            error_code="INTERNAL_ERROR",
            detail="An unexpected error occurred",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        ),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register all global exception handlers on the FastAPI app.

    Args:
        app: The FastAPI application instance.
    """
    app.add_exception_handler(NebulaXError, nebula_x_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(RequestValidationError, validation_error_handler)  # type: ignore[arg-type]
    app.add_exception_handler(Exception, unhandled_error_handler)
