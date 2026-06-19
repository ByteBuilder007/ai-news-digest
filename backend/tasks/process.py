import asyncio

from backend.core.logging import get_logger
from backend.tasks.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(bind=True, max_retries=2)
def process_article(self, article_id: str):
    """Run AI pipeline on a single article. Uses sync DB for Docker compat."""
    logger.info("processing_article", article_id=article_id)
    loop = asyncio.new_event_loop()
    try:
        result = loop.run_until_complete(_do_process(article_id))
        logger.info("process_complete", result=result)
        return result
    except Exception as exc:
        logger.error("process_failed", article_id=article_id, error=str(exc))
        raise self.retry(exc=exc, countdown=30)
    finally:
        loop.close()


async def _do_process(article_id: str) -> dict:
    from backend.ai.pipeline import AIPipeline
    from backend.db import get_sync_db
    from backend.models.article import Article
    from backend.models.category import Category
    from sqlalchemy import select

    with get_sync_db() as db:
        result = db.execute(select(Article).where(Article.id == article_id))
        article = result.scalar_one_or_none()

        if not article:
            return {"error": "Article not found"}
        if article.is_processed:
            return {"status": "already_processed"}

        pipeline = AIPipeline()
        text = article.content or article.summary or article.title
        ai_result = await pipeline.process(text)

        article.ai_summary = ai_result.get("summary")
        article.ai_summary_short = ai_result.get("summary_short")
        article.importance_score = ai_result.get("score")
        article.sentiment = ai_result.get("sentiment")
        article.impact_analysis = ai_result.get("impact")
        article.is_processed = True

        category_names = ai_result.get("categories", [])
        if category_names:
            cats = db.execute(
                select(Category).where(Category.name.in_(category_names))
            ).scalars().all()
            article.categories = cats

        try:
            from backend.dedup.semantic import SemanticDedup

            dedup = SemanticDedup()
            article.embedding = dedup.encode(f"{article.title} {article.ai_summary or ''}")
        except Exception:
            pass

        db.commit()

        return {
            "article_id": article_id,
            "score": article.importance_score,
            "sentiment": article.sentiment,
            "categories": category_names,
        }
