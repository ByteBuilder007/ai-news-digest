import uuid
from datetime import datetime

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.models.base import Base


class Event(Base):
    __tablename__ = "events"

    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Representative article (most authoritative source)
    representative_article_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True
    )

    # Event metadata
    first_seen_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    last_updated_at: Mapped[datetime] = mapped_column(
        default=datetime.utcnow, onupdate=datetime.utcnow
    )

    # Categories
    primary_category: Mapped[str | None] = mapped_column(String(50), nullable=True)
    importance_score: Mapped[str | None] = mapped_column(String(1), nullable=True)

    # Counts
    article_count: Mapped[int] = mapped_column(default=1)

    # Relationships
    articles: Mapped[list["Article"]] = relationship(
        "Article", back_populates="event", lazy="selectin"
    )
