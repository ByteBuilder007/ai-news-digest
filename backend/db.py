from contextlib import asynccontextmanager, contextmanager

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import Session, sessionmaker

from backend.config import settings

# Async engine (for FastAPI routes)
engine = create_async_engine(
    settings.database_url,
    echo=settings.is_development,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)

# Sync engine (for Celery tasks — avoids asyncpg greenlet issues in Docker)
_sync_url = settings.database_url_sync or settings.database_url.replace(
    "+asyncpg", ""
).replace("postgresql+asyncpg", "postgresql")
sync_engine = create_engine(_sync_url, echo=settings.is_development)
SyncSessionLocal = sessionmaker(bind=sync_engine, expire_on_commit=False, autoflush=False)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


@contextmanager
def get_sync_db() -> Session:
    """Synchronous session for Celery tasks."""
    with SyncSessionLocal() as session:
        try:
            yield session
        finally:
            session.close()
