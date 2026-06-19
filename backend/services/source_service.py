from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.source import Source
from backend.schemas.source import SourceCreate, SourceUpdate


class SourceService:
    """Service layer for source operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, source_id: UUID) -> Source | None:
        result = await self.db.execute(select(Source).where(Source.id == source_id))
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Source | None:
        result = await self.db.execute(select(Source).where(Source.slug == slug))
        return result.scalar_one_or_none()

    async def list_active(self) -> list[Source]:
        result = await self.db.execute(
            select(Source).where(Source.is_active == True).order_by(Source.priority)
        )
        return result.scalars().all()

    async def create(self, data: SourceCreate) -> Source:
        source = Source(**data.model_dump())
        self.db.add(source)
        await self.db.commit()
        await self.db.refresh(source)
        return source

    async def update(self, source_id: UUID, data: SourceUpdate) -> Source | None:
        source = await self.get_by_id(source_id)
        if not source:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(source, field, value)

        await self.db.commit()
        await self.db.refresh(source)
        return source
