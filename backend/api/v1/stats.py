"""轻量级统计接口，供外部系统（如 Trade）接入。无需认证。"""

from datetime import date, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.db import get_db
from backend.models.article import Article
from backend.models.source import Source

router = APIRouter()
limiter = Limiter(key_func=get_remote_address)

# 情绪标签 → 中文映射
SENTIMENT_MAP = {
    "bullish_tech": "🟢 利好科技",
    "bearish_market": "🔴 利空市场",
    "neutral": "⚪ 中性",
    "high_risk": "🟠 高风险",
}


@router.get("/today")
@limiter.limit("30/minute")
async def get_today_stats(
    request: Request,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """返回今日市场情绪摘要。无需认证，供 Trade 等外部系统调用。"""
    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)

    # 已处理的文章，按重要性排序
    result = await db.execute(
        select(Article)
        .options(selectinload(Article.source))
        .where(
            Article.is_processed == True,
            Article.published_at >= today_start,
        )
        .order_by(desc(Article.published_at))
    )
    articles = result.scalars().all()

    if not articles:
        return {
            "date": str(date.today()),
            "total": 0,
            "sentiment": "no_data",
            "sentiment_label": "📭 今日暂无",
            "by_importance": {},
            "top_headlines": [],
        }

    # 按重要性统计
    by_importance: dict[str, int] = {}
    sentiment_counts: dict[str, int] = {}
    for a in articles:
        score = a.importance_score or "C"
        by_importance[score] = by_importance.get(score, 0) + 1
        if a.sentiment:
            sentiment_counts[a.sentiment] = sentiment_counts.get(a.sentiment, 0) + 1

    # 主导情绪
    dominant = max(sentiment_counts, key=sentiment_counts.get) if sentiment_counts else "neutral"

    # 前 5 条重点新闻
    top = sorted(
        [a for a in articles if a.importance_score in ("S", "A")],
        key=lambda a: (0 if a.importance_score == "S" else 1, -(a.published_at.timestamp() if a.published_at else 0)),
    )[:5]

    return {
        "date": str(date.today()),
        "total": len(articles),
        "sentiment": dominant,
        "sentiment_label": SENTIMENT_MAP.get(dominant, dominant),
        "by_importance": by_importance,
        "top_headlines": [
            {
                "title": a.title,
                "importance": a.importance_score,
                "sentiment": a.sentiment,
                "source": a.source.name if a.source else None,
            }
            for a in top
        ],
    }
