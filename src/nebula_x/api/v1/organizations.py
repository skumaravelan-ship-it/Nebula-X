"""Organizations API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Query, status

from nebula_x.dependencies import OrganizationSvc
from nebula_x.schemas.common import PaginatedResponse
from nebula_x.schemas.organization import OrganizationCreate, OrganizationResponse, OrganizationUpdate

router = APIRouter()


@router.post(
    "/",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new organization",
)
async def create_organization(
    obj_in: OrganizationCreate,
    service: OrganizationSvc,
) -> OrganizationResponse:
    """Create a new organization."""
    org = await service.create(obj_in)
    return org  # type: ignore[return-value]


@router.get(
    "/",
    response_model=PaginatedResponse[OrganizationResponse],
    summary="List organizations",
)
async def list_organizations(
    service: OrganizationSvc,
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(50, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[OrganizationResponse]:
    """List active organizations with pagination."""
    skip = (page - 1) * size
    items, total = await service.list(skip=skip, limit=size)
    pages = (total + size - 1) // size

    return PaginatedResponse(
        items=list(items),  # type: ignore[arg-type]
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@router.get(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Get an organization by ID",
)
async def get_organization(
    organization_id: UUID,
    service: OrganizationSvc,
) -> OrganizationResponse:
    """Get a specific organization by its UUID."""
    org = await service.get_by_id(organization_id)
    return org  # type: ignore[return-value]


@router.patch(
    "/{organization_id}",
    response_model=OrganizationResponse,
    summary="Update an organization",
)
async def update_organization(
    organization_id: UUID,
    obj_in: OrganizationUpdate,
    service: OrganizationSvc,
) -> OrganizationResponse:
    """Partially update an organization."""
    org = await service.update(organization_id, obj_in)
    return org  # type: ignore[return-value]


@router.delete(
    "/{organization_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an organization",
)
async def delete_organization(
    organization_id: UUID,
    service: OrganizationSvc,
) -> None:
    """Soft delete an organization."""
    await service.soft_delete(organization_id)
