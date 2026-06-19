import asyncio

import httpx

from backend.crawler.base import BaseCrawler
from backend.models.source import Source


class APICrawler(BaseCrawler):
    """Crawler for API-based sources (e.g., Hacker News)."""

    async def fetch(self, source: Source) -> list[dict]:
        self.logger.info("fetching_api", source=source.name, url=str(source.url))

        if "hackernews" in source.slug.lower() or "news.ycombinator" in str(source.url):
            return await self._fetch_hackernews(source)

        # Generic API fetch
        return await self._fetch_generic(source)

    async def _fetch_hackernews(self, source: Source) -> list[dict]:
        """Fetch top stories from Hacker News API."""
        base_url = "https://hacker-news.firebaseio.com/v0"

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Get top story IDs
                response = await client.get(f"{base_url}/topstories.json")
                response.raise_for_status()
                story_ids = response.json()[:30]  # Top 30

                # Fetch details for each story (with concurrency limit)
                articles = []
                semaphore = asyncio.Semaphore(10)

                async def fetch_story(story_id: int):
                    async with semaphore:
                        try:
                            resp = await client.get(
                                f"{base_url}/item/{story_id}.json", timeout=10.0
                            )
                            resp.raise_for_status()
                            data = resp.json()

                            if not data or data.get("type") != "story":
                                return None

                            # Get URL - use HN discussion URL if no external URL
                            url = data.get("url")
                            if not url:
                                url = f"https://news.ycombinator.com/item?id={story_id}"

                            return {
                                "title": self.clean_text(data.get("title", "")),
                                "url": url,
                                "summary": None,
                                "content": None,
                                "author": data.get("by"),
                                "published_at": self._timestamp_to_datetime(data.get("time")),
                                "image_url": None,
                                "hn_score": data.get("score"),
                                "hn_comments": data.get("descendants", 0),
                            }
                        except Exception as e:
                            self.logger.warning(
                                "hn_story_fetch_failed", story_id=story_id, error=str(e)
                            )
                            return None

                tasks = [fetch_story(sid) for sid in story_ids]
                results = await asyncio.gather(*tasks, return_exceptions=True)

                for result in results:
                    if isinstance(result, dict):
                        articles.append(result)

                self.logger.info("hackernews_fetched", count=len(articles))
                return articles

        except httpx.HTTPError as e:
            self.logger.error("hackernews_fetch_failed", error=str(e))
            return []

    async def _fetch_generic(self, source: Source) -> list[dict]:
        """Generic API fetch - override for specific APIs."""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(str(source.url))
                response.raise_for_status()
                data = response.json()

                # Assume data is a list of articles or has an 'articles' key
                articles_data = data if isinstance(data, list) else data.get("articles", [])

                return [
                    {
                        "title": self.clean_text(a.get("title", "")),
                        "url": a.get("url") or a.get("link", ""),
                        "summary": self.clean_text(a.get("summary", a.get("description"))),
                        "content": self.clean_text(a.get("content")),
                        "author": a.get("author"),
                        "published_at": self.parse_date(a.get("published_at", a.get("pubDate"))),
                        "image_url": a.get("image_url") or a.get("image"),
                    }
                    for a in articles_data
                    if a.get("title") and (a.get("url") or a.get("link"))
                ]

        except httpx.HTTPError as e:
            self.logger.error("api_fetch_failed", source=source.name, error=str(e))
            return []

    def _timestamp_to_datetime(self, timestamp: int | None):
        """Convert Unix timestamp to datetime."""
        from datetime import datetime, timezone

        if timestamp:
            return datetime.fromtimestamp(timestamp, tz=timezone.utc).replace(tzinfo=None)
        return None
