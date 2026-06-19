from datetime import date, datetime

from backend.core.logging import get_logger
from backend.digest.formatter import DigestFormatter
from backend.models.article import Article
from backend.models.digest import Digest

logger = get_logger(__name__)


class DigestGenerator:
    """Generate daily news digest from processed articles."""

    def __init__(self):
        self.formatter = DigestFormatter()

    async def generate(self, articles: list[Article], digest_date: date | None = None) -> Digest:
        if not digest_date:
            digest_date = date.today()

        s_articles = [a for a in articles if a.importance_score == "S"]
        a_articles = [a for a in articles if a.importance_score == "A"]
        s_articles.sort(key=lambda x: x.published_at or datetime.min, reverse=True)
        a_articles.sort(key=lambda x: x.published_at or datetime.min, reverse=True)

        all_ranked = s_articles + a_articles

        # AI-powered sections
        trends = await self._discover_trends(all_ranked)
        briefing = await self._generate_briefing(all_ranked, digest_date)

        markdown_content = self.formatter.to_markdown(
            s_articles, a_articles, digest_date, trends=trends, briefing=briefing
        )
        html_content = self.formatter.to_html(
            s_articles, a_articles, digest_date, trends=trends, briefing=briefing
        )

        digest = Digest(
            date=digest_date,
            title=f"全球重点新闻日报 — {digest_date.strftime('%Y年%m月%d日')}",
            content=markdown_content,
            content_html=html_content,
            ai_briefing=briefing or None,
            ai_trends=trends or None,
            s_count=len(s_articles),
            a_count=len(a_articles),
            total_count=len(articles),
            generated_by="ai",
        )

        logger.info(
            "digest_generated",
            date=str(digest_date),
            s_count=len(s_articles),
            a_count=len(a_articles),
        )
        return digest

    async def _discover_trends(self, articles: list[Article]) -> str:
        """Use AI to identify emerging trends and new narratives."""
        if not articles:
            return ""

        # Build context: top 30 article titles + categories
        lines = []
        for a in articles[:30]:
            cats = ", ".join(c.name for c in a.categories) if a.categories else "未分类"
            lines.append(f"- [{cats}] {a.title}")

        context = "\n".join(lines)

        prompt = f"""你是一名顶级新闻趋势分析师。根据以下今日重要新闻标题，识别 **2-3 个新兴趋势或新叙事**。

新闻列表：
{context}

请用中文回答，格式如下：

## 趋势一：[趋势名称]
- **信号**：[这个趋势的早期信号是什么]
- **影响**：[可能产生什么影响]
- **相关新闻**：[提到 2-3 条相关标题]

## 趋势二：...

只输出最重要的 2-3 个趋势，每个 80-120 字。如果无明显趋势就说"今日无显著新兴趋势"。
"""

        try:
            from backend.ai.pipeline import AIPipeline

            pipeline = AIPipeline()
            result = await pipeline.client.complete(
                prompt=prompt, temperature=0.5, max_tokens=800
            )
            return result.strip()
        except Exception as e:
            logger.error("trend_discovery_failed", error=str(e))
            return ""

    async def _generate_briefing(self, articles: list[Article], digest_date: date) -> str:
        """Generate a compact morning briefing: 5 key items + market outlook."""
        if not articles:
            return ""

        lines = []
        for a in articles[:20]:
            score = a.importance_score or "A"
            sentiment = a.sentiment or "neutral"
            title = a.title
            summary = a.ai_summary_short or ""
            lines.append(f"[{score}级][{sentiment}] {title} — {summary}")

        context = "\n".join(lines)

        prompt = f"""你是一名资深财经编辑。基于以下今日重点新闻，生成一份晨报简报。

新闻：
{context}

请用中文输出：

## 今日五件大事
1. **[标题]**：一句话说明（30字内）
2. ...
(选最重要的 5 条，按重要程度排序)

## 市场情绪预判
- **科技股**：[看涨/看跌/中性] — 一句话理由
- **A股/中国**：[看涨/看跌/中性] — 一句话理由
- **全球宏观**：[看涨/看跌/中性] — 一句话理由

简洁专业，总字数 300 字以内。
"""

        try:
            from backend.ai.pipeline import AIPipeline

            pipeline = AIPipeline()
            result = await pipeline.client.complete(
                prompt=prompt, temperature=0.4, max_tokens=600
            )
            return result.strip()
        except Exception as e:
            logger.error("briefing_failed", error=str(e))
            return ""

