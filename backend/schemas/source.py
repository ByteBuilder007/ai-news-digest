from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, HttpUrl


class SourceBase(BaseModel):
    name: str
    slug: str
    url: HttpUrl
    type: str  # rss, api, web
    language: str = "en"
    country: str | None = None
    category: str | None = None
    is_active: bool = True
    priority: int = 100
    authorship_score: int = 50


class SourceCreate(SourceBase):
    config: str | None = None
    fetch_interval_minutes: int = 30


class SourceUpdate(BaseModel):
    name: str | None = None
    url: HttpUrl | None = None
    is_active: bool | None = None
    priority: int | None = None
    fetch_interval_minutes: int | None = None
    config: str | None = None


class SourceOut(SourceBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    config: str | None = None
    last_fetched_at: datetime | None = None
    fetch_interval_minutes: int
    created_at: datetime
    updated_at: datetime

    article_count: int = 0
