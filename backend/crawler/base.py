from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any

from backend.core.logging import get_logger

logger = get_logger(__name__)


class BaseCrawler(ABC):
    """Base class for all news crawlers."""

    def __init__(self):
        self.logger = get_logger(self.__class__.__name__)

    @abstractmethod
    async def fetch(self, source: Any) -> list[dict]:
        """Fetch articles from the source.

        Args:
            source: Source model instance

        Returns:
            List of article dicts with keys: title, url, summary, content,
            author, published_at, image_url
        """
        pass

    def clean_text(self, text: str | None) -> str | None:
        """Clean and normalize text content."""
        if not text:
            return None
        return " ".join(text.split())

    def parse_date(self, date_input: str | datetime | None) -> datetime | None:
        """Parse various date formats. Returns timezone-naive datetime."""
        if not date_input:
            return None

        # Handle datetime objects directly (e.g. from feedparser)
        if isinstance(date_input, datetime):
            if date_input.tzinfo is not None:
                return date_input.replace(tzinfo=None)
            return date_input

        from dateutil import parser

        try:
            dt = parser.parse(date_input)
            if dt.tzinfo is not None:
                dt = dt.replace(tzinfo=None)
            return dt
        except (ValueError, TypeError):
            return None
