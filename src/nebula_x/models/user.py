"""User model."""

from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nebula_x.models.base import Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from nebula_x.models.lab_session import LabSession
    from nebula_x.models.organization import Organization


class UserRole(str, enum.Enum):
    """Roles defining user permissions."""

    ADMIN = "admin"
    INSTRUCTOR = "instructor"
    LEARNER = "learner"


class User(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    """A user in the system, belonging to an organization."""

    __tablename__ = "users"

    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="userrole_enum", create_type=False),
        default=UserRole.LEARNER,
        nullable=False,
    )
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    organization_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("organizations.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )

    # Relationships
    organization: Mapped["Organization"] = relationship(back_populates="users")
    lab_sessions: Mapped[list["LabSession"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
