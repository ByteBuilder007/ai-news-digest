from datetime import datetime

from sqlalchemy import Boolean, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base


class Source(Base):
    __tablename__ = "sources"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    url: Mapped[str] = mapped_column(String(500), nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)  # rss, api, web
    language: Mapped[str] = mapped_column(String(10), default="en")
    country: Mapped[str] = mapped_column(String(10), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=True)
    config: Mapped[str | None] = mapped_column(Text, nullable=True)  # JSON config
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    priority: Mapped[int] = mapped_column(Integer, default=100)
    last_fetched_at: Mapped[datetime | None] = mapped_column(nullable=True)
    fetch_interval_minutes: Mapped[int] = mapped_column(Integer, default=30)
    authorship_score: Mapped[int] = mapped_column(Integer, default=50)  # 0-100, for dedup

    articles: Mapped[list["Article"]] = relationship(
        "Article", back_populates="source", lazy="selectin"
    )
