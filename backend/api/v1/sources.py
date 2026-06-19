from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.deps import verify_api_key
from backend.core.cache import cache_get, cache_set
from backend.db import get_db
from backend.models.source import Source
from backend.schemas.source import SourceCreate, SourceOut, SourceUpdate

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.get("", response_model=list[SourceOut])
@limiter.limit("30/minute")
async def list_sources(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    is_active: bool | None = None,
):
    cache_key = f"sources:list:{skip}:{limit}:{is_active}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    query = select(Source)
    if is_active is not None:
        query = query.where(Source.is_active == is_active)

    query = query.order_by(Source.priority).offset(skip).limit(limit)
    result = await db.execute(query)
    data = result.scalars().all()
    await cache_set(
        cache_key,
        [SourceOut.model_validate(s).model_dump(mode="json") for s in data],
        ttl=600,
    )
    return data


@router.get("/{source_id}", response_model=SourceOut)
@limiter.limit("30/minute")
async def get_source(
    source_id: UUID,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()

    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    return source


@router.post("", response_model=SourceOut, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
async def create_source(
    source: SourceCreate,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(verify_api_key)],
):
    db_source = Source(**source.model_dump())
    db.add(db_source)
    await db.commit()
    await db.refresh(db_source)
    return db_source


@router.patch("/{source_id}", response_model=SourceOut)
@limiter.limit("10/minute")
async def update_source(
    source_id: UUID,
    update: SourceUpdate,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(verify_api_key)],
):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()

    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(source, field, value)

    await db.commit()
    await db.refresh(source)
    return source


@router.post("/{source_id}/trigger")
@limiter.limit("5/minute")
async def trigger_source_crawl(
    source_id: UUID,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(verify_api_key)],
):
    result = await db.execute(select(Source).where(Source.id == source_id))
    source = result.scalar_one_or_none()

    if not source:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")

    from backend.tasks.crawl import crawl_source

    task = crawl_source.delay(str(source_id))
    return {"task_id": task.id, "status": "queued"}
