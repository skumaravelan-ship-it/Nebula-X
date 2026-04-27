"""Lab session model."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nebula_x.models.base import Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from nebula_x.models.organization import Organization
    from nebula_x.models.user import User


class LabSessionStatus(str, enum.Enum):
    """Status lifecycle of a lab session."""

    PENDING = "pending"
    PROVISIONING = "provisioning"
    ACTIVE = "active"
    EXPIRED = "expired"
    FAILED = "failed"
    TERMINATED = "terminated"


class LabSession(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    """A provisioned infrastructure lab session for a user."""

    __tablename__ = "lab_sessions"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    status: Mapped[LabSessionStatus] = mapped_column(
        String(50),
        default=LabSessionStatus.PENDING,
        nullable=False,
        index=True,
    )
    lab_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Timing
    started_at: Mapped[datetime | None] = mapped_column(nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(nullable=True, index=True)

    # Flexible metadata (e.g., connection strings, provider details)
    metadata_: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)

    # Idempotency key for provisioning worker (Phase 2)
    idempotency_key: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)

    # Foreign Keys
    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="lab_sessions")
    user: Mapped["User"] = relationship(back_populates="lab_sessions")
