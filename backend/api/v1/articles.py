from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.api.deps import verify_api_key
from backend.api.v1.auth import get_current_user
from backend.core.cache import cache_get, cache_set
from backend.db import get_db
from backend.models.article import Article
from backend.models.user import User
from backend.schemas.article import ArticleOut, ArticleUpdate

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.get("", response_model=list[ArticleOut])
@limiter.limit("60/minute")
async def list_articles(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    importance: str | None = None,
    is_processed: bool | None = None,
    category: str | None = None,
    sort_by: str = Query("published_at", pattern="^(published_at|created_at|importance_score)$"),
    user: User | None = Depends(get_current_user),
):
    cache_key = f"articles:list:{skip}:{limit}:{importance or 'all'}:{is_processed}:{category or 'all'}:{sort_by}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    sort_column = getattr(Article, sort_by)
    query = (
        select(Article)
        .options(selectinload(Article.source), selectinload(Article.categories))
        .order_by(desc(sort_column))
    )

    if importance:
        query = query.where(Article.importance_score == importance.upper())
    if is_processed is not None:
        query = query.where(Article.is_processed == is_processed)

    query = query.offset(skip).limit(limit)
    result = await db.execute(query)
    articles = result.scalars().all()

    response = []
    for article in articles:
        data = ArticleOut.model_validate(article)
        data.source_name = article.source.name if article.source else None
        response.append(data)

    await cache_set(
        cache_key,
        [ArticleOut.model_validate(a).model_dump(mode="json") for a in response],
        ttl=120,
    )
    return response


@router.get("/{article_id}", response_model=ArticleOut)
@limiter.limit("60/minute")
async def get_article(
    article_id: UUID,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: User | None = Depends(get_current_user),
):
    cache_key = f"article:detail:{article_id}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    result = await db.execute(
        select(Article)
        .options(selectinload(Article.source), selectinload(Article.categories))
        .where(Article.id == article_id)
    )
    article = result.scalar_one_or_none()

    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")

    data = ArticleOut.model_validate(article)
    data.source_name = article.source.name if article.source else None
    await cache_set(cache_key, ArticleOut.model_validate(data).model_dump(mode="json"), ttl=300)
    return data


@router.patch("/{article_id}", response_model=ArticleOut)
@limiter.limit("10/minute")
async def update_article(
    article_id: UUID,
    update: ArticleUpdate,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(verify_api_key)],
):
    result = await db.execute(
        select(Article)
        .options(selectinload(Article.source), selectinload(Article.categories))
        .where(Article.id == article_id)
    )
    article = result.scalar_one_or_none()

    if not article:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Article not found")

    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(article, field, value)

    await db.commit()
    await db.refresh(article)

    data = ArticleOut.model_validate(article)
    data.source_name = article.source.name if article.source else None
    return data
