"""FastAPI dependencies for route injection."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from nebula_x.db.session import get_db_session
from nebula_x.services.lab_session import LabSessionService
from nebula_x.services.organization import OrganizationService
from nebula_x.services.user import UserService


async def get_db() -> AsyncSession:
    """Dependency to get a database session."""
    # We use get_db_session() generator from the session module
    async for session in get_db_session():
        yield session


# Annotated dependencies for cleaner route signatures
DBSession = Annotated[AsyncSession, Depends(get_db)]


def get_organization_service(db: DBSession) -> OrganizationService:
    """Dependency to get the OrganizationService."""
    return OrganizationService(db)


def get_user_service(db: DBSession) -> UserService:
    """Dependency to get the UserService."""
    return UserService(db)


def get_lab_session_service(db: DBSession) -> LabSessionService:
    """Dependency to get the LabSessionService."""
    return LabSessionService(db)


# Annotated service dependencies
OrganizationSvc = Annotated[OrganizationService, Depends(get_organization_service)]
UserSvc = Annotated[UserService, Depends(get_user_service)]
LabSessionSvc = Annotated[LabSessionService, Depends(get_lab_session_service)]
