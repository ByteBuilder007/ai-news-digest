from datetime import date

from sqlalchemy import Date, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.models.base import Base


class Digest(Base):
    __tablename__ = "digests"

    date: Mapped[date] = mapped_column(Date, nullable=False, unique=True, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_html: Mapped[str | None] = mapped_column(Text, nullable=True)

    # AI-generated sections
    ai_briefing: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_trends: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Stats
    s_count: Mapped[int] = mapped_column(default=0)
    a_count: Mapped[int] = mapped_column(default=0)
    total_count: Mapped[int] = mapped_column(default=0)

    # Generation metadata
    generated_by: Mapped[str | None] = mapped_column(String(50), nullable=True)
    generation_time_ms: Mapped[int | None] = mapped_column(nullable=True)

    # Status
    is_published: Mapped[bool] = mapped_column(default=False)
    published_at: Mapped[date | None] = mapped_column(Date, nullable=True)
