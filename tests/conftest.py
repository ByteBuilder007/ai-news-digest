import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker

TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/news_digest_test"


@pytest_asyncio.fixture(scope="session")
async def setup_database():
    """Create test database tables."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)

    from backend.models.base import Base

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db():
    """Provide a database session for tests."""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
    TestingSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with TestingSessionLocal() as session:
        yield session
        await session.rollback()

    await engine.dispose()
