from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, HttpUrl

from backend.schemas.category import CategoryOut


class ArticleBase(BaseModel):
    title: str
    url: HttpUrl
    summary: str | None = None
    content: str | None = None
    author: str | None = None
    published_at: datetime | None = None
    image_url: HttpUrl | None = None


class ArticleCreate(ArticleBase):
    source_id: UUID
    language: str | None = None
    word_count: int | None = None


class ArticleUpdate(BaseModel):
    ai_summary: str | None = None
    ai_summary_short: str | None = None
    importance_score: str | None = None
    sentiment: str | None = None
    impact_analysis: str | None = None
    is_processed: bool | None = None
    is_duplicate: bool | None = None
    is_featured: bool | None = None
    event_id: UUID | None = None


class ArticleOut(ArticleBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    source_id: UUID
    event_id: UUID | None = None

    # AI fields
    ai_summary: str | None = None
    ai_summary_short: str | None = None
    importance_score: str | None = None
    sentiment: str | None = None
    impact_analysis: str | None = None

    # Status
    is_processed: bool
    is_duplicate: bool
    is_featured: bool

    # Metadata
    language: str | None = None
    word_count: int | None = None

    created_at: datetime
    updated_at: datetime

    # Relationships
    source_name: str | None = None
    categories: list[CategoryOut] = []
