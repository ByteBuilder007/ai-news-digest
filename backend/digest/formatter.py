from datetime import date

from backend.core.logging import get_logger
from backend.models.article import Article

logger = get_logger(__name__)


class DigestFormatter:
    """Format digest content in Markdown and HTML."""

    def to_markdown(
        self,
        s_articles: list[Article],
        a_articles: list[Article],
        digest_date: date,
        trends: str = "",
        briefing: str = "",
    ) -> str:
        """Generate Markdown formatted digest."""
        lines = [
            f"# 今日全球重点新闻 — {digest_date.strftime('%Y年%m月%d日')}",
            "",
            f"> 共筛选出 **{len(s_articles)}** 条 S 级重点、**{len(a_articles)}** 条 A 级重要新闻",
            "",
            "---",
            "",
        ]

        # AI 晨报（放在最前面，提要式）
        if briefing:
            lines.extend(
                [
                    "## 🌅 AI 晨报",
                    "",
                    briefing,
                    "",
                    "---",
                    "",
                ]
            )

        # S级重点
        if s_articles:
            lines.extend(
                [
                    "## S级重点（必须关注）",
                    "",
                ]
            )
            for i, article in enumerate(s_articles, 1):
                lines.extend(self._format_article_markdown(article, i))

        # A级重点
        if a_articles:
            lines.extend(
                [
                    "",
                    "## A级重点（重要了解）",
                    "",
                ]
            )
            for i, article in enumerate(a_articles, 1):
                lines.extend(self._format_article_markdown(article, i))

        # 今日趋势
        lines.extend(
            [
                "",
                "---",
                "",
                "## 📈 今日趋势",
                "",
            ]
        )
        # AI trend discovery
        if trends:
            lines.extend(
                [
                    "### 🔍 AI 趋势发现",
                    "",
                    trends,
                    "",
                ]
            )
        lines.extend(self._format_trends(s_articles + a_articles))

        # 今日风险提示
        lines.extend(
            [
                "",
                "---",
                "",
                "## ⚠️ 今日风险提示",
                "",
            ]
        )
        lines.extend(self._format_risk_alerts(s_articles + a_articles))

        # 分类统计
        lines.extend(
            [
                "",
                "---",
                "",
                "## 今日分类统计",
                "",
            ]
        )
        lines.extend(self._format_category_stats(s_articles + a_articles))

        lines.extend(
            [
                "",
                "---",
                "",
                "*本日报由 AI 自动生成，仅供参考。*",
            ]
        )

        return "\n".join(lines)

    def _format_article_markdown(self, article: Article, index: int) -> list[str]:
        """Format a single article in Markdown."""
        sentiment_emoji = {
            "bullish_tech": "🟢",
            "bearish_market": "🔴",
            "neutral": "⚪",
            "high_risk": "🟡",
        }.get(article.sentiment or "neutral", "⚪")

        lines = [
            f"### {index}. {article.title}",
            "",
        ]

        if article.ai_summary_short:
            lines.append(f"**一句话：** {article.ai_summary_short}")
            lines.append("")

        if article.ai_summary:
            lines.append(f"**摘要：** {article.ai_summary}")
            lines.append("")

        if article.impact_analysis:
            lines.append(f"**影响分析：** {article.impact_analysis}")
            lines.append("")

        # Categories
        if article.categories:
            cats = " | ".join([c.name for c in article.categories])
            lines.append(f"**分类：** {cats}")

        lines.append(f"**情绪：** {sentiment_emoji} {article.sentiment or 'neutral'}")
        lines.append(f"**来源：** {article.source.name if article.source else 'Unknown'}")

        if article.url:
            lines.append(f"**链接：** [{article.url}]({article.url})")

        lines.append("")

        return lines

    def _format_category_stats(self, articles: list[Article]) -> list[str]:
        """Format category statistics."""
        from collections import Counter

        all_cats = []
        for a in articles:
            for c in a.categories:
                all_cats.append(c.name)

        counts = Counter(all_cats)
        lines = []
        for cat, count in counts.most_common():
            lines.append(f"- **{cat}**：{count} 条")

        if not lines:
            lines.append("- 暂无分类数据")

        return lines

    def _format_sentiment_summary(self, articles: list[Article]) -> list[str]:
        """Format sentiment summary."""
        from collections import Counter

        sentiments = [a.sentiment or "neutral" for a in articles]
        counts = Counter(sentiments)

        sentiment_labels = {
            "bullish_tech": "利好科技",
            "bearish_market": "利空市场",
            "neutral": "中性",
            "high_risk": "高风险",
        }

        lines = []
        for sentiment, count in counts.most_common():
            label = sentiment_labels.get(sentiment, sentiment)
            lines.append(f"- **{label}**：{count} 条")

        if not lines:
            lines.append("- 暂无情绪数据")

        return lines

    def _format_trends(self, articles: list[Article]) -> list[str]:
        """Generate trend analysis for key categories."""
        from collections import Counter, defaultdict

        lines = []

        # Focus categories for trends
        trend_categories = {"AI", "金融", "地缘政治", "科技", "加密货币", "能源", "中国", "美国", "欧洲"}

        # Group articles by trend-relevant category
        cat_articles: dict[str, list[Article]] = defaultdict(list)
        for a in articles:
            for c in a.categories:
                if c.name in trend_categories:
                    cat_articles[c.name].append(a)

        # Generate trend summaries for categories with enough articles
        top_cats = sorted(cat_articles.keys(), key=lambda k: len(cat_articles[k]), reverse=True)[:8]

        for cat_name in top_cats:
            cat_list = cat_articles[cat_name]
            if len(cat_list) < 1:
                continue

            # Analyze sentiment distribution
            sentiments = Counter(a.sentiment or "neutral" for a in cat_list)
            dominant = sentiments.most_common(1)[0][0]
            dominant_label = {
                "bullish_tech": "利好信号",
                "bearish_market": "利空信号",
                "neutral": "中性偏稳",
                "high_risk": "风险关注",
            }.get(dominant, dominant)

            # Get top keywords from titles
            titles = " | ".join(a.title[:30] for a in cat_list[:3])

            lines.append(f"**{cat_name}**（{len(cat_list)} 篇）— {dominant_label}")
            lines.append(f"> {titles}...")
            lines.append("")

        if not lines:
            lines.append("今日无明显趋势聚簇，各领域分散关注。")
            lines.append("")

        return lines

    def _format_risk_alerts(self, articles: list[Article]) -> list[str]:
        """Extract and format high-risk articles as risk alerts."""
        lines = []

        high_risk_articles = [a for a in articles if a.sentiment == "high_risk"]

        if not high_risk_articles:
            lines.append("今日暂无高风险事件，市场情绪总体稳定。")
            lines.append("")
            return lines

        lines.append(f"共识别 **{len(high_risk_articles)}** 条高风险事件：")
        lines.append("")

        for i, article in enumerate(high_risk_articles, 1):
            lines.append(f"### {i}. {article.title}")
            lines.append("")

            if article.ai_summary_short:
                lines.append(f"**摘要：** {article.ai_summary_short}")
                lines.append("")

            if article.impact_analysis:
                lines.append(f"**影响：** {article.impact_analysis}")
                lines.append("")

            if article.categories:
                cats = "、".join(c.name for c in article.categories)
                lines.append(f"**相关领域：** {cats}")
                lines.append("")

            if article.source:
                lines.append(f"**来源：** {article.source.name}")
                lines.append("")

            lines.append("")

        return lines

    def to_html(
        self,
        s_articles: list[Article],
        a_articles: list[Article],
        digest_date: date,
        trends: str = "",
        briefing: str = "",
    ) -> str:
        """Generate HTML formatted digest."""
        import markdown

        md_content = self.to_markdown(
            s_articles, a_articles, digest_date, trends=trends, briefing=briefing
        )
        return markdown.markdown(md_content, extensions=["tables", "fenced_code"])
