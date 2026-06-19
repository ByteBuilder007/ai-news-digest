from uuid import UUID

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.models.article import Article
from backend.schemas.article import ArticleCreate, ArticleUpdate


class ArticleService:
    """Service layer for article operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, article_id: UUID) -> Article | None:
        result = await self.db.execute(select(Article).where(Article.id == article_id))
        return result.scalar_one_or_none()

    async def list_articles(
        self,
        skip: int = 0,
        limit: int = 20,
        importance: str | None = None,
        is_processed: bool | None = None,
    ) -> list[Article]:
        query = select(Article).order_by(desc(Article.published_at))

        if importance:
            query = query.where(Article.importance_score == importance.upper())
        if is_processed is not None:
            query = query.where(Article.is_processed == is_processed)

        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def count(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(Article))
        return result.scalar() or 0

    async def create(self, data: ArticleCreate) -> Article:
        article = Article(**data.model_dump())
        self.db.add(article)
        await self.db.commit()
        await self.db.refresh(article)
        return article

    async def update(self, article_id: UUID, data: ArticleUpdate) -> Article | None:
        article = await self.get_by_id(article_id)
        if not article:
            return None

        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(article, field, value)

        await self.db.commit()
        await self.db.refresh(article)
        return article
