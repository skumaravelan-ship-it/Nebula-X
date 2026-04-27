"""Shared Pydantic schemas for the API."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class HealthResponse(BaseModel):
    """Response model for the health check endpoint."""

    status: str
    version: str
    timestamp: str


class ErrorResponse(BaseModel):
    """Standardized error response body."""

    error_code: str
    detail: str
    status_code: int
    timestamp: str
    errors: list[Any] | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    """Generic wrapper for paginated list endpoints."""

    model_config = ConfigDict(from_attributes=True)

    items: list[T]
    total: int
    page: int = Field(ge=1)
    size: int = Field(ge=1, le=100)
    pages: int
