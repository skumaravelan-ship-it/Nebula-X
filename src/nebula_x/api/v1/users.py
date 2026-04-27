"""Users API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Query, status

from nebula_x.dependencies import UserSvc
from nebula_x.schemas.common import PaginatedResponse
from nebula_x.schemas.user import UserCreate, UserResponse, UserUpdate

router = APIRouter()


@router.post(
    "/",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new user",
)
async def create_user(
    obj_in: UserCreate,
    service: UserSvc,
) -> UserResponse:
    """Create a new user."""
    user = await service.create(obj_in)
    return user  # type: ignore[return-value]


@router.get(
    "/",
    response_model=PaginatedResponse[UserResponse],
    summary="List users",
)
async def list_users(
    service: UserSvc,
    organization_id: UUID | None = Query(None, description="Filter by organization ID"),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(50, ge=1, le=100, description="Items per page"),
) -> PaginatedResponse[UserResponse]:
    """List active users with pagination and optional organization filter."""
    skip = (page - 1) * size
    items, total = await service.list(organization_id=organization_id, skip=skip, limit=size)
    pages = (total + size - 1) // size

    return PaginatedResponse(
        items=list(items),  # type: ignore[arg-type]
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get a user by ID",
)
async def get_user(
    user_id: UUID,
    service: UserSvc,
) -> UserResponse:
    """Get a specific user by their UUID."""
    user = await service.get_by_id(user_id)
    return user  # type: ignore[return-value]


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user",
)
async def update_user(
    user_id: UUID,
    obj_in: UserUpdate,
    service: UserSvc,
) -> UserResponse:
    """Partially update a user."""
    user = await service.update(user_id, obj_in)
    return user  # type: ignore[return-value]


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a user",
)
async def delete_user(
    user_id: UUID,
    service: UserSvc,
) -> None:
    """Soft delete a user."""
    await service.soft_delete(user_id)
