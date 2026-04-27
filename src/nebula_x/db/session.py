"""Database engine and session management.

Provides the async engine and session factory for SQLAlchemy 2.0.
"""

from __future__ import annotations

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from nebula_x.config import Settings, get_settings

# Global engine and session factory to be initialized during app lifespan
engine: AsyncEngine | None = None
async_session_factory: async_sessionmaker[AsyncSession] | None = None


def init_db(settings: Settings) -> None:
    """Initialize the database engine and session factory.

    Args:
        settings: Application settings containing DATABASE_URL.
    """
    global engine, async_session_factory

    # Engine configuration tuned for asyncpg
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_size=20,
        max_overflow=10,
        pool_pre_ping=True,
    )

    async_session_factory = async_sessionmaker(
        engine,
        expire_on_commit=False,
        autoflush=False,
        autocommit=False,
    )


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get a database session.

    Yields:
        An async database session.

    Raises:
        RuntimeError: If init_db() has not been called.
    """
    if async_session_factory is None:
        raise RuntimeError("Database not initialized. Call init_db() first.")

    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
