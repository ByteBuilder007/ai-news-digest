from backend.core.logging import get_logger
from backend.tasks.celery_app import celery_app

logger = get_logger(__name__)


@celery_app.task(bind=True, max_retries=2)
def dedup_articles(self):
    """Run deduplication on processed articles. Uses sync DB."""
    logger.info("starting_dedup_task")

    from backend.db import get_sync_db
    from backend.dedup.aggregator import EventAggregator
    from backend.models.event import Event
    from sqlalchemy import select, func

    try:
        with get_sync_db() as db:
            aggregator = EventAggregator()
            # aggregator.aggregate uses async DB; run it via asyncio
            import asyncio

            loop = asyncio.new_event_loop()
            try:
                loop.run_until_complete(aggregator.aggregate(db))
            finally:
                loop.close()

            event_count = db.execute(select(func.count()).select_from(Event)).scalar()
            logger.info("dedup_complete", events_created=event_count)
            return {"status": "success", "events_created": event_count}

    except Exception as exc:
        logger.error("dedup_failed", error=str(exc))
        raise self.retry(exc=exc, countdown=120)
