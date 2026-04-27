"""User business logic service."""

from __future__ import annotations

from typing import Sequence
from uuid import UUID

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from nebula_x.exceptions import ConflictError, NotFoundError
from nebula_x.models.user import User
from nebula_x.schemas.user import UserCreate, UserUpdate
from nebula_x.services.organization import OrganizationService

logger = structlog.get_logger(__name__)


class UserService:
    """Service encapsulating User business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.org_service = OrganizationService(db)

    async def get_by_id(self, user_id: UUID) -> User:
        """Get a user by ID."""
        stmt = select(User).where(
            User.id == user_id,
            User.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundError("User not found", resource_type="User", resource_id=str(user_id))

        return user

    async def get_by_email(self, email: str) -> User | None:
        """Get a user by email."""
        stmt = select(User).where(
            User.email == email,
            User.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, organization_id: UUID | None = None, skip: int = 0, limit: int = 100) -> tuple[Sequence[User], int]:
        """List active users with pagination and optional organization filter."""
        conditions = [User.deleted_at.is_(None)]
        if organization_id:
            conditions.append(User.organization_id == organization_id)

        # Get total count
        count_stmt = select(func.count(User.id)).where(*conditions)
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar_one() or 0

        # Get paginated items
        stmt = (
            select(User)
            .where(*conditions)
            .order_by(User.full_name)
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def create(self, obj_in: UserCreate) -> User:
        """Create a new user."""
        # Validate organization exists
        await self.org_service.get_by_id(obj_in.organization_id)

        # Check email uniqueness
        existing = await self.get_by_email(obj_in.email)
        if existing:
            raise ConflictError(f"User with email '{obj_in.email}' already exists.", conflict_field="email")

        db_obj = User(
            email=obj_in.email,
            full_name=obj_in.full_name,
            role=obj_in.role,
            organization_id=obj_in.organization_id,
            is_active=obj_in.is_active,
        )
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("user_created", user_id=str(db_obj.id), email=db_obj.email)
        return db_obj

    async def update(self, user_id: UUID, obj_in: UserUpdate) -> User:
        """Update a user."""
        db_obj = await self.get_by_id(user_id)

        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)

        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("user_updated", user_id=str(db_obj.id))
        return db_obj

    async def soft_delete(self, user_id: UUID) -> None:
        """Soft delete a user."""
        from datetime import datetime, timezone

        db_obj = await self.get_by_id(user_id)
        db_obj.deleted_at = datetime.now(timezone.utc)
        
        await self.db.commit()
        logger.info("user_deleted", user_id=str(user_id))
