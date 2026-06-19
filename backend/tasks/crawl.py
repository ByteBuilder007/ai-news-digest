import asyncio
from datetime import datetime

from backend.core.logging import get_logger
from backend.tasks.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task
def crawl_all_sources():
    """Crawl all active sources."""
    from backend.db import get_sync_db
    from backend.models.source import Source
    from sqlalchemy import select

    with get_sync_db() as db:
        result = db.execute(select(Source).where(Source.is_active == True))
        sources = result.scalars().all()

        results = []
        for source in sources:
            task = crawl_source.delay(str(source.id))
            results.append({"source_id": str(source.id), "task_id": task.id})

        return {"sources_queued": len(results), "tasks": results}


@celery_app.task(bind=True, max_retries=3)
def crawl_source(self, source_id: str):
    """Crawl a single news source. Uses sync DB to avoid Docker asyncpg issues."""
    logger.info("crawling_source", source_id=source_id)

    # Async fetch + sync DB store
    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(_do_crawl(source_id))
        logger.info("crawl_complete", source_id=source_id, articles_count=len(result))
        return {"source_id": source_id, "articles_found": len(result), "articles": result}
    except Exception as exc:
        logger.error("crawl_failed", source_id=source_id, error=str(exc))
        raise self.retry(exc=exc, countdown=60)
    finally:
        loop.close()


async def _do_crawl(source_id: str) -> list[dict]:
    """Async: fetch articles from source, then sync: store in DB."""
    from backend.db import get_sync_db
    from backend.models.source import Source
    from backend.models.article import Article
    from sqlalchemy import select

    # 1. Get source info (sync)
    with get_sync_db() as db:
        result = db.execute(select(Source).where(Source.id == source_id))
        source = result.scalar_one_or_none()
        if not source or not source.is_active:
            return []

    # 2. Fetch articles (async — crawlers use httpx)
    if source.type == "rss":
        from backend.crawler.rss import RSSCrawler

        articles = await RSSCrawler().fetch(source)
    elif source.type == "api":
        from backend.crawler.api import APICrawler

        articles = await APICrawler().fetch(source)
    elif source.type == "web":
        from backend.crawler.web import WebCrawler

        articles = await WebCrawler().fetch(source)
    else:
        return []

    # 3. Store articles (sync DB)
    with get_sync_db() as db:
        stored = []
        for data in articles:
            url = str(data["url"])
            existing = db.execute(select(Article).where(Article.url == url)).scalar_one_or_none()
            if existing:
                continue

            article = Article(
                source_id=source.id,
                title=data["title"],
                url=url,
                summary=data.get("summary"),
                content=data.get("content"),
                author=data.get("author"),
                published_at=data.get("published_at"),
                image_url=data.get("image_url"),
                language=source.language,
            )
            db.add(article)
            db.flush()
            stored.append(article)

        source.last_fetched_at = datetime.utcnow()
        db.commit()

        # Trigger AI processing
        from backend.tasks.process import process_article

        for article in stored:
            process_article.delay(str(article.id))

        return [{"id": str(a.id), "title": a.title} for a in stored]
