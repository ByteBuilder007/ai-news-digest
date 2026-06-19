from celery import Celery
from celery.signals import setup_logging

from backend.config import settings

celery_app = Celery(
    "news_digest",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=[
        "backend.tasks.crawl",
        "backend.tasks.process",
        "backend.tasks.digest",
        "backend.tasks.dedup",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    worker_prefetch_multiplier=1,
    beat_schedule={
        "crawl-all-sources": {
            "task": "backend.tasks.crawl.crawl_all_sources",
            "schedule": 1800.0,  # 30 minutes (triggers process per article)
        },
        "dedup-articles": {
            "task": "backend.tasks.dedup.dedup_articles",
            "schedule": 2100.0,  # 35 minutes (after crawl + process)
        },
        "generate-daily-digest": {
            "task": "backend.tasks.digest.generate_daily_digest_task",
            "schedule": 7200.0,  # 2 hours (after dedup complete)
        },
    },
)


@setup_logging.connect
def config_loggers(**kwargs):
    from backend.core.logging import configure_logging

    configure_logging()
