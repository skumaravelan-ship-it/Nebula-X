"""Main API router."""

from fastapi import APIRouter

from nebula_x.api.v1 import lab_sessions, organizations, users

api_router = APIRouter()

api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(lab_sessions.router, prefix="/lab-sessions", tags=["lab-sessions"])
