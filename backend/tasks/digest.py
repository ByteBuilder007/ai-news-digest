from datetime import date, datetime

from backend.core.logging import get_logger
from backend.tasks.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task
def generate_daily_digest_task():
    """Generate daily digest — Celery task wrapper. Uses sync DB."""
    return generate_daily_digest()


def generate_daily_digest(db=None):
    """Generate today's news digest from S and A rated articles."""
    from backend.db import get_sync_db, SyncSessionLocal
    from backend.digest.generator import DigestGenerator
    from backend.models.article import Article
    from backend.models.digest import Digest
    from sqlalchemy import desc, select
    from sqlalchemy.orm import selectinload

    if db is None:
        db = SyncSessionLocal()
        should_close = True
    else:
        should_close = False

    try:
        today = date.today()

        # Only use articles crawled today to avoid mixing with old content
        start_of_day = datetime.combine(today, datetime.min.time())
        query = (
            select(Article)
            .options(selectinload(Article.source), selectinload(Article.categories))
            .where(
                Article.importance_score.in_(["S", "A"]),
                Article.is_duplicate == False,
                Article.is_processed == True,
                Article.created_at >= start_of_day,
            )
            .order_by(Article.importance_score.asc(), desc(Article.published_at))
        )

        articles = db.execute(query).scalars().all()

        if not articles:
            logger.warning("no_articles_for_digest", date=str(today))
            return None

        import asyncio

        generator = DigestGenerator()
        loop = asyncio.new_event_loop()
        try:
            digest = loop.run_until_complete(generator.generate(articles, digest_date=today))
        finally:
            loop.close()

        existing = db.execute(select(Digest).where(Digest.date == today)).scalar_one_or_none()

        if existing:
            existing.content = digest.content
            existing.content_html = digest.content_html
            existing.ai_briefing = digest.ai_briefing
            existing.ai_trends = digest.ai_trends
            existing.s_count = digest.s_count
            existing.a_count = digest.a_count
            existing.total_count = digest.total_count
        else:
            db.add(digest)

        db.commit()

        logger.info(
            "digest_generated",
            date=str(today),
            s_count=digest.s_count,
            a_count=digest.a_count,
        )

        return {
            "date": str(today),
            "s_count": digest.s_count,
            "a_count": digest.a_count,
            "total": digest.total_count,
        }

    finally:
        if should_close:
            db.close()
