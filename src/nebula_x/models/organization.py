"""Organization model."""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from nebula_x.models.base import Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from nebula_x.models.lab_session import LabSession
    from nebula_x.models.user import User


class Organization(UUIDMixin, TimestampMixin, SoftDeleteMixin, Base):
    """An organization/company that users belong to."""

    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)

    # Relationships
    users: Mapped[list["User"]] = relationship(
        back_populates="organization",
        cascade="all, delete-orphan",
    )
    lab_sessions: Mapped[list["LabSession"]] = relationship(
        back_populates="organization",
        cascade="all, delete-orphan",
    )
