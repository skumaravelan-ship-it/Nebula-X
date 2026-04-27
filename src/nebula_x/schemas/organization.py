"""Organization schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from slugify import slugify


class OrganizationBase(BaseModel):
    """Base schema for an organization."""

    name: str = Field(..., min_length=2, max_length=255)
    slug: str = Field(..., max_length=255)
    is_active: bool = True

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str) -> str:
        """Ensure slug is URL safe."""
        return slugify(v)


class OrganizationCreate(OrganizationBase):
    """Schema for creating a new organization."""

    # Slug can be omitted, it will be generated from name if not provided
    slug: str | None = Field(None, max_length=255)  # type: ignore[assignment]

    @model_validator(mode="before")
    @classmethod
    def generate_slug_if_missing(cls, data: Any) -> Any:
        """Auto-generate slug from name if not provided."""
        if isinstance(data, dict):
            if not data.get("slug") and data.get("name"):
                data["slug"] = slugify(data["name"])
        return data


class OrganizationUpdate(BaseModel):
    """Schema for updating an existing organization."""

    name: str | None = Field(None, min_length=2, max_length=255)
    slug: str | None = Field(None, max_length=255)
    is_active: bool | None = None

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, v: str | None) -> str | None:
        """Ensure slug is URL safe."""
        if v is not None:
            return slugify(v)
        return v


class OrganizationResponse(OrganizationBase):
    """Schema for returning an organization."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime
    updated_at: datetime
