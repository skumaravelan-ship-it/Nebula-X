"""FastAPI application factory and configuration."""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from nebula_x.api.router import api_router
from nebula_x.config import get_settings
from nebula_x.db.session import engine, init_db
from nebula_x.exceptions import register_exception_handlers
from nebula_x.logging import setup_logging
from nebula_x.schemas.common import HealthResponse

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan context manager (startup/shutdown events)."""
    settings = get_settings()

    # Configure logging first
    setup_logging(settings)
    
    # Initialize database engine
    init_db(settings)
    
    logger.info("app_startup", version=settings.APP_VERSION, debug=settings.DEBUG)
    yield
    
    logger.info("app_shutdown")
    
    # Dispose of engine connection pool
    if engine is not None:
        await engine.dispose()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.

    Returns:
        The configured FastAPI application instance.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Nebula-X API",
        lifespan=lifespan,
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Register global exception handlers
    register_exception_handlers(app)

    # Add Health check
    @app.get("/health", response_model=HealthResponse, tags=["health"])
    async def health_check() -> HealthResponse:
        from datetime import datetime, timezone
        return HealthResponse(
            status="healthy",
            version=settings.APP_VERSION,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )

    # Mount API router
    app.include_router(api_router, prefix="/api/v1")

    return app
