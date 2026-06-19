import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base

# Association table for article-category many-to-many
article_categories = Table(
    "article_categories",
    Base.metadata,
    Column(
        "article_id",
        UUID(as_uuid=True),
        ForeignKey("articles.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "category_id",
        UUID(as_uuid=True),
        ForeignKey("categories.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Article(Base):
    __tablename__ = "articles"

    # Source reference
    source_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("sources.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Event reference (for deduplication)
    event_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("events.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Original content
    title: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    url: Mapped[str] = mapped_column(String(1000), nullable=False, unique=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    author: Mapped[str | None] = mapped_column(String(255), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    image_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    # AI processed fields
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_summary_short: Mapped[str | None] = mapped_column(String(200), nullable=True)
    importance_score: Mapped[str | None] = mapped_column(
        String(1), nullable=True, default=None
    )  # S, A, B, C
    sentiment: Mapped[str | None] = mapped_column(String(20), nullable=True)
    impact_analysis: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Processing status
    is_processed: Mapped[bool] = mapped_column(default=False, index=True)
    is_duplicate: Mapped[bool] = mapped_column(default=False, index=True)
    is_featured: Mapped[bool] = mapped_column(default=False)

    # Metadata
    word_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    language: Mapped[str | None] = mapped_column(String(10), nullable=True)

    # Vector embedding for semantic deduplication
    embedding: Mapped[list[float] | None] = mapped_column(Vector(384), nullable=True)

    # Relationships
    source: Mapped["Source"] = relationship("Source", back_populates="articles")
    event: Mapped["Event | None"] = relationship("Event", back_populates="articles")
    categories: Mapped[list["Category"]] = relationship(
        "Category", secondary=article_categories, back_populates="articles"
    )

    # Indexes (is_processed/is_duplicate/title/event_id already have index=True on mapped_column)
    __table_args__ = (
        Index("ix_articles_importance_score", "importance_score"),
        Index("ix_articles_published_at", "published_at"),
    )
