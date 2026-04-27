"""Lab sessions API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Query, status

from nebula_x.dependencies import LabSessionSvc
from nebula_x.models.lab_session import LabSessionStatus
from nebula_x.schemas.common import PaginatedResponse
from nebula_x.schemas.lab_session import LabSessionCreate, LabSessionResponse, LabSessionStatusUpdate, LabSessionUpdate

router = APIRouter()


@router.post(
    "/",
    response_model=LabSessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new lab session",
)
async def create_lab_session(
    obj_in: LabSessionCreate,
    service: LabSessionSvc,
) -> LabSessionResponse:
    """Create a new lab session in PENDING status."""
    session = await service.create(obj_in)
    return session  # type: ignore[return-value]


@router.get(
    "/",
    response_model=PaginatedResponse[LabSessionResponse],
    summary="List lab sessions",
)
async def list_lab_sessions(
    service: LabSessionSvc,
    organization_id: UUID | None = Query(None, description="Filter by organization ID"),
    user_id: UUID | None = Query(None, description="Filter by user ID"),
    session_status: LabSessionStatus | None = Query(None, alias="status", description="Filter by status"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(50, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[LabSessionResponse]:
    """List lab sessions with pagination and optional filters."""
    skip = (page - 1) * size
    items, total = await service.list(
        organization_id=organization_id,
        user_id=user_id,
        status=session_status,
        skip=skip,
        limit=size,
    )
    pages = (total + size - 1) // size

    return PaginatedResponse(
        items=list(items),  # type: ignore[arg-type]
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@router.get(
    "/{session_id}",
    response_model=LabSessionResponse,
    summary="Get a lab session by ID",
)
async def get_lab_session(
    session_id: UUID,
    service: LabSessionSvc,
) -> LabSessionResponse:
    """Get a specific lab session by its UUID."""
    session = await service.get_by_id(session_id)
    return session  # type: ignore[return-value]


@router.patch(
    "/{session_id}",
    response_model=LabSessionResponse,
    summary="Update lab session details",
)
async def update_lab_session(
    session_id: UUID,
    obj_in: LabSessionUpdate,
    service: LabSessionSvc,
) -> LabSessionResponse:
    """Partially update lab session details (not status)."""
    session = await service.update(session_id, obj_in)
    return session  # type: ignore[return-value]


@router.patch(
    "/{session_id}/status",
    response_model=LabSessionResponse,
    summary="Update a lab session's status",
)
async def update_lab_session_status(
    session_id: UUID,
    obj_in: LabSessionStatusUpdate,
    service: LabSessionSvc,
) -> LabSessionResponse:
    """Update a lab session's status, enforcing valid state transitions."""
    session = await service.update_status(session_id, obj_in.status)
    return session  # type: ignore[return-value]


@router.delete(
    "/{session_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a lab session",
)
async def delete_lab_session(
    session_id: UUID,
    service: LabSessionSvc,
) -> None:
    """Soft delete (terminate) a lab session."""
    await service.soft_delete(session_id)
