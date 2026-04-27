"""Organization business logic service."""

from __future__ import annotations

from typing import Sequence
from uuid import UUID

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from nebula_x.exceptions import ConflictError, NotFoundError
from nebula_x.models.organization import Organization
from nebula_x.schemas.organization import OrganizationCreate, OrganizationUpdate

logger = structlog.get_logger(__name__)


class OrganizationService:
    """Service encapsulating Organization business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, organization_id: UUID) -> Organization:
        """Get an organization by ID."""
        stmt = select(Organization).where(
            Organization.id == organization_id,
            Organization.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        organization = result.scalar_one_or_none()

        if not organization:
            raise NotFoundError("Organization not found", resource_type="Organization", resource_id=str(organization_id))

        return organization

    async def get_by_slug(self, slug: str) -> Organization | None:
        """Get an organization by slug."""
        stmt = select(Organization).where(
            Organization.slug == slug,
            Organization.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list(self, skip: int = 0, limit: int = 100) -> tuple[Sequence[Organization], int]:
        """List active organizations with pagination."""
        # Get total count
        count_stmt = select(func.count(Organization.id)).where(Organization.deleted_at.is_(None))
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar_one() or 0

        # Get paginated items
        stmt = (
            select(Organization)
            .where(Organization.deleted_at.is_(None))
            .order_by(Organization.name)
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def create(self, obj_in: OrganizationCreate) -> Organization:
        """Create a new organization."""
        existing = await self.get_by_slug(obj_in.slug)
        if existing:
            raise ConflictError(f"Organization with slug '{obj_in.slug}' already exists.", conflict_field="slug")

        db_obj = Organization(
            name=obj_in.name,
            slug=obj_in.slug,
            is_active=obj_in.is_active,
        )
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("organization_created", organization_id=str(db_obj.id), slug=db_obj.slug)
        return db_obj

    async def update(self, organization_id: UUID, obj_in: OrganizationUpdate) -> Organization:
        """Update an organization."""
        db_obj = await self.get_by_id(organization_id)

        update_data = obj_in.model_dump(exclude_unset=True)
        if "slug" in update_data and update_data["slug"] != db_obj.slug:
            existing = await self.get_by_slug(update_data["slug"])
            if existing:
                raise ConflictError(f"Organization with slug '{update_data['slug']}' already exists.", conflict_field="slug")

        for field, value in update_data.items():
            setattr(db_obj, field, value)

        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("organization_updated", organization_id=str(db_obj.id))
        return db_obj

    async def soft_delete(self, organization_id: UUID) -> None:
        """Soft delete an organization."""
        from datetime import datetime, timezone

        db_obj = await self.get_by_id(organization_id)
        db_obj.deleted_at = datetime.now(timezone.utc)
        
        await self.db.commit()
        logger.info("organization_deleted", organization_id=str(organization_id))
