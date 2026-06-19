from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.deps import verify_api_key
from backend.api.v1.auth import get_current_user
from backend.core.cache import cache_delete, cache_get, cache_set
from backend.db import get_db
from backend.models.digest import Digest
from backend.models.user import User
from backend.schemas.digest import DigestOut

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)


@router.get("", response_model=list[DigestOut])
@limiter.limit("30/minute")
async def list_digests(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    user: User | None = Depends(get_current_user),
):
    cache_key = f"digest:list:{skip}:{limit}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    query = select(Digest).order_by(desc(Digest.date)).offset(skip).limit(limit)
    result = await db.execute(query)
    data = result.scalars().all()
    await cache_set(
        cache_key,
        [DigestOut.model_validate(d).model_dump(mode="json") for d in data],
        ttl=300,
    )
    return data


@router.get("/today", response_model=DigestOut)
@limiter.limit("60/minute")
async def get_today_digest(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: User | None = Depends(get_current_user),
):
    today = date.today()
    cache_key = f"digest:today:{today.isoformat()}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    result = await db.execute(select(Digest).where(Digest.date == today))
    digest = result.scalar_one_or_none()

    if not digest:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Today's digest not found. Try generating one first.",
        )

    await cache_set(cache_key, DigestOut.model_validate(digest).model_dump(mode="json"), ttl=600)
    return digest


@router.get("/{digest_date}", response_model=DigestOut)
@limiter.limit("30/minute")
async def get_digest(
    digest_date: date,
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    user: User | None = Depends(get_current_user),
):
    cache_key = f"digest:date:{digest_date.isoformat()}"
    cached = await cache_get(cache_key)
    if cached:
        return cached

    result = await db.execute(select(Digest).where(Digest.date == digest_date))
    digest = result.scalar_one_or_none()

    if not digest:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Digest not found")

    await cache_set(cache_key, DigestOut.model_validate(digest).model_dump(mode="json"), ttl=3600)
    return digest


@router.post("/generate", response_model=DigestOut)
@limiter.limit("5/minute")
async def generate_digest(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
    api_key: Annotated[str, Depends(verify_api_key)],
):
    from backend.tasks.digest import generate_daily_digest

    digest = generate_daily_digest()  # Uses sync session internally
    await cache_delete(f"digest:today:{date.today().isoformat()}")
    await cache_delete(f"digest:list:0:10")
    return digest
