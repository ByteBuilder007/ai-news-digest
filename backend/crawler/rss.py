import feedparser
import httpx

from backend.crawler.base import BaseCrawler
from backend.models.source import Source


class RSSCrawler(BaseCrawler):
    """Crawler for RSS/Atom feeds using feedparser."""

    async def fetch(self, source: Source) -> list[dict]:
        self.logger.info("fetching_rss", source=source.name, url=str(source.url))

        try:
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                response = await client.get(str(source.url))
                response.raise_for_status()
        except httpx.HTTPError as e:
            self.logger.error("rss_fetch_failed", source=source.name, error=str(e))
            return []

        articles = self._parse_feed(response.text, source)
        self.logger.info("rss_parsed", source=source.name, count=len(articles))
        return articles

    def _parse_feed(self, xml_content: str, source: Source) -> list[dict]:
        """Parse RSS/Atom XML content using feedparser."""
        try:
            feed = feedparser.parse(xml_content)
        except Exception as e:
            self.logger.error("feed_parse_error", source=source.name, error=str(e))
            return []

        articles = []
        for entry in feed.entries:
            article = self._extract_entry(entry, source)
            if article:
                articles.append(article)

        return articles

    def _extract_entry(self, entry, source: Source) -> dict | None:
        """Extract article data from a feedparser entry."""
        title = getattr(entry, "title", None)
        link = getattr(entry, "link", None)

        if not title or not link:
            return None

        # Get summary/description
        summary = getattr(entry, "summary", None) or getattr(entry, "description", None)

        # Get content (full article body if available)
        content = summary
        if hasattr(entry, "content") and entry.content:
            content = entry.content[0].value

        # Get published date
        published = None
        if hasattr(entry, "published"):
            published = self.parse_date(entry.published)
        elif hasattr(entry, "updated"):
            published = self.parse_date(entry.updated)

        # Get author
        author = getattr(entry, "author", None)
        if not author and hasattr(entry, "authors") and entry.authors:
            author = entry.authors[0].get("name")

        # Get image
        image_url = self._extract_image(entry)

        return {
            "title": self.clean_text(title),
            "url": link,
            "summary": self.clean_text(summary),
            "content": self.clean_text(content),
            "author": self.clean_text(author),
            "published_at": published,
            "image_url": image_url,
        }

    def _extract_image(self, entry) -> str | None:
        """Try to extract image URL from feed entry."""
        # Try media content
        if hasattr(entry, "media_content") and entry.media_content:
            for media in entry.media_content:
                if media.get("type", "").startswith("image/"):
                    return media.get("url")

        # Try enclosures
        if hasattr(entry, "enclosures") and entry.enclosures:
            for enc in entry.enclosures:
                if enc.get("type", "").startswith("image/"):
                    return enc.get("href")

        # Try media thumbnail
        if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
            return entry.media_thumbnail[0].get("url")

        return None
