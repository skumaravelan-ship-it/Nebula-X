"""Lab session schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from nebula_x.models.lab_session import LabSessionStatus


class LabSessionBase(BaseModel):
    """Base schema for a lab session."""

    title: str = Field(..., min_length=2, max_length=255)
    description: str | None = Field(None, max_length=1000)
    lab_type: str = Field(..., min_length=2, max_length=100)
    organization_id: UUID
    user_id: UUID


class LabSessionCreate(LabSessionBase):
    """Schema for creating a new lab session."""

    metadata_: dict[str, Any] | None = None


class LabSessionUpdate(BaseModel):
    """Schema for updating an existing lab session details."""

    title: str | None = Field(None, min_length=2, max_length=255)
    description: str | None = Field(None, max_length=1000)
    metadata_: dict[str, Any] | None = None


class LabSessionStatusUpdate(BaseModel):
    """Schema for updating a lab session's status."""

    status: LabSessionStatus


class LabSessionResponse(LabSessionBase):
    """Schema for returning a lab session."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    status: LabSessionStatus
    started_at: datetime | None
    expires_at: datetime | None
    metadata_: dict[str, Any] | None
    idempotency_key: str | None
    created_at: datetime
    updated_at: datetime
