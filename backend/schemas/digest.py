from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class DigestBase(BaseModel):
    date: date
    title: str
    content: str
    content_html: str | None = None


class DigestCreate(DigestBase):
    s_count: int = 0
    a_count: int = 0
    total_count: int = 0
    generated_by: str | None = None
    generation_time_ms: int | None = None


class DigestOut(DigestBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    s_count: int
    a_count: int
    total_count: int
    generated_by: str | None = None
    generation_time_ms: int | None = None
    ai_briefing: str | None = None
    ai_trends: str | None = None
    is_published: bool
    published_at: date | None = None
    created_at: datetime
    updated_at: datetime
