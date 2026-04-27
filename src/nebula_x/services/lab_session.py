"""Lab session business logic service."""

from __future__ import annotations

from typing import Sequence
from uuid import UUID

import structlog
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from nebula_x.exceptions import NotFoundError, ValidationError
from nebula_x.models.lab_session import LabSession, LabSessionStatus
from nebula_x.schemas.lab_session import LabSessionCreate, LabSessionUpdate
from nebula_x.services.organization import OrganizationService
from nebula_x.services.user import UserService

logger = structlog.get_logger(__name__)


# Define valid state transitions
VALID_TRANSITIONS = {
    LabSessionStatus.PENDING: {LabSessionStatus.PROVISIONING, LabSessionStatus.FAILED, LabSessionStatus.TERMINATED},
    LabSessionStatus.PROVISIONING: {LabSessionStatus.ACTIVE, LabSessionStatus.FAILED, LabSessionStatus.TERMINATED},
    LabSessionStatus.ACTIVE: {LabSessionStatus.EXPIRED, LabSessionStatus.TERMINATED},
    LabSessionStatus.EXPIRED: {LabSessionStatus.TERMINATED},  # Can be archived/deleted via terminated state
    LabSessionStatus.FAILED: {LabSessionStatus.TERMINATED},
    LabSessionStatus.TERMINATED: set(), # Terminal state
}


class LabSessionService:
    """Service encapsulating Lab Session business logic."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.org_service = OrganizationService(db)
        self.user_service = UserService(db)

    async def get_by_id(self, session_id: UUID) -> LabSession:
        """Get a lab session by ID."""
        stmt = select(LabSession).where(
            LabSession.id == session_id,
            LabSession.deleted_at.is_(None),
        )
        result = await self.db.execute(stmt)
        session = result.scalar_one_or_none()

        if not session:
            raise NotFoundError("Lab session not found", resource_type="LabSession", resource_id=str(session_id))

        return session

    async def list(
        self,
        organization_id: UUID | None = None,
        user_id: UUID | None = None,
        status: LabSessionStatus | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[Sequence[LabSession], int]:
        """List active lab sessions with pagination and optional filters."""
        conditions = [LabSession.deleted_at.is_(None)]
        if organization_id:
            conditions.append(LabSession.organization_id == organization_id)
        if user_id:
            conditions.append(LabSession.user_id == user_id)
        if status:
            conditions.append(LabSession.status == status)

        # Get total count
        count_stmt = select(func.count(LabSession.id)).where(*conditions)
        count_result = await self.db.execute(count_stmt)
        total = count_result.scalar_one() or 0

        # Get paginated items
        stmt = (
            select(LabSession)
            .where(*conditions)
            .order_by(LabSession.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        return items, total

    async def create(self, obj_in: LabSessionCreate) -> LabSession:
        """Create a new lab session."""
        # Validate organization and user exist
        await self.org_service.get_by_id(obj_in.organization_id)
        user = await self.user_service.get_by_id(obj_in.user_id)
        
        if user.organization_id != obj_in.organization_id:
            raise ValidationError("User does not belong to the specified organization", field="user_id")

        db_obj = LabSession(
            title=obj_in.title,
            description=obj_in.description,
            lab_type=obj_in.lab_type,
            organization_id=obj_in.organization_id,
            user_id=obj_in.user_id,
            metadata_=obj_in.metadata_,
            status=LabSessionStatus.PENDING,
        )
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("lab_session_created", session_id=str(db_obj.id), lab_type=db_obj.lab_type)
        return db_obj

    async def update(self, session_id: UUID, obj_in: LabSessionUpdate) -> LabSession:
        """Update a lab session."""
        db_obj = await self.get_by_id(session_id)

        update_data = obj_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_obj, field, value)

        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("lab_session_updated", session_id=str(db_obj.id))
        return db_obj

    async def update_status(self, session_id: UUID, new_status: LabSessionStatus) -> LabSession:
        """Update a lab session's status with transition validation."""
        db_obj = await self.get_by_id(session_id)
        
        if new_status == db_obj.status:
            return db_obj # No-op
            
        allowed_transitions = VALID_TRANSITIONS.get(db_obj.status, set())
        if new_status not in allowed_transitions:
            raise ValidationError(
                f"Invalid status transition from {db_obj.status} to {new_status}",
                field="status"
            )

        db_obj.status = new_status
        await self.db.commit()
        await self.db.refresh(db_obj)
        
        logger.info("lab_session_status_changed", session_id=str(db_obj.id), new_status=new_status)
        return db_obj

    async def soft_delete(self, session_id: UUID) -> None:
        """Soft delete a lab session."""
        from datetime import datetime, timezone

        db_obj = await self.get_by_id(session_id)
        db_obj.deleted_at = datetime.now(timezone.utc)
        # Terminate if active/provisioning
        if db_obj.status in (LabSessionStatus.PENDING, LabSessionStatus.PROVISIONING, LabSessionStatus.ACTIVE):
            db_obj.status = LabSessionStatus.TERMINATED
        
        await self.db.commit()
        logger.info("lab_session_deleted", session_id=str(session_id))
