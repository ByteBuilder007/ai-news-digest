from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from backend.core.logging import get_logger
from backend.dedup.semantic import SemanticDedup
from backend.dedup.text import TextDedup
from backend.models.article import Article
from backend.models.event import Event
from backend.models.source import Source

logger = get_logger(__name__)


class EventAggregator:
    """Aggregate duplicate articles into events."""

    def __init__(self):
        self.text_dedup = TextDedup()
        self.semantic_dedup = SemanticDedup()

    async def aggregate(self, db: AsyncSession, article_ids: list[str] | None = None):
        """Find and aggregate duplicate articles into events.

        Args:
            db: Database session
            article_ids: Optional list of article IDs to check. If None, checks all unprocessed articles.
        """
        # Fetch articles to check
        query = (
            select(Article)
            .options(selectinload(Article.source), selectinload(Article.categories))
            .where(
                Article.is_duplicate == False,
                Article.is_processed == True,
                Article.event_id.is_(None),
            )
        )

        if article_ids:
            query = query.where(Article.id.in_(article_ids))

        result = await db.execute(query)
        articles = result.scalars().all()

        if len(articles) < 2:
            logger.info("not_enough_articles_for_aggregation", count=len(articles))
            return

        logger.info("starting_aggregation", article_count=len(articles))

        # Get titles and texts for comparison
        titles = [a.title for a in articles]
        texts = [f"{a.title} {a.ai_summary or a.summary or ''}" for a in articles]

        # Use stored embeddings where available, fallback to on-the-fly encoding
        stored_embeddings = [a.embedding for a in articles]
        if all(e is not None and len(e) > 0 for e in stored_embeddings):
            semantic_groups = self.semantic_dedup.find_duplicates_by_embeddings(stored_embeddings)
        else:
            semantic_groups = self.semantic_dedup.find_duplicates(texts)

        # Find text-based duplicates
        text_groups = self.text_dedup.find_duplicates(titles)

        # Merge groups (union of both methods)
        all_groups = self._merge_groups(text_groups, semantic_groups, len(articles))

        # Create events for each group
        created_events = 0
        for group in all_groups:
            if len(group) < 2:
                continue

            group_articles = [articles[i] for i in group]
            await self._create_event(db, group_articles)
            created_events += 1

        await db.commit()
        logger.info(
            "aggregation_complete", events_created=created_events, articles_checked=len(articles)
        )

    def _merge_groups(
        self, text_groups: list[list[int]], semantic_groups: list[list[int]], n: int
    ) -> list[list[int]]:
        """Merge duplicate groups from both methods using union-find."""
        parent = list(range(n))

        def find(x: int) -> int:
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]

        def union(x: int, y: int):
            px, py = find(x), find(y)
            if px != py:
                parent[px] = py

        # Union all pairs in text groups
        for group in text_groups:
            for i in range(1, len(group)):
                union(group[0], group[i])

        # Union all pairs in semantic groups
        for group in semantic_groups:
            for i in range(1, len(group)):
                union(group[0], group[i])

        # Build final groups
        groups: dict[int, list[int]] = {}
        for i in range(n):
            root = find(i)
            if root not in groups:
                groups[root] = []
            groups[root].append(i)

        return [g for g in groups.values() if len(g) > 1]

    async def _create_event(self, db: AsyncSession, articles: list[Article]):
        """Create an event from a group of duplicate articles."""
        # Find the most authoritative source
        representative = await self._pick_representative(db, articles)

        # Determine primary category from articles
        categories = set()
        for a in articles:
            for c in a.categories:
                categories.add(c.name)

        primary_category = list(categories)[0] if categories else None

        # Get highest importance score
        scores = [a.importance_score for a in articles if a.importance_score]
        best_score = min(scores) if scores else None  # S < A < B < C

        # Create event
        event = Event(
            title=representative.title,
            description=representative.ai_summary,
            representative_article_id=representative.id,
            primary_category=primary_category,
            importance_score=best_score,
            article_count=len(articles),
        )
        db.add(event)
        await db.flush()  # Get event ID

        # Mark duplicates and link to event
        for article in articles:
            if article.id != representative.id:
                article.is_duplicate = True
            article.event_id = event.id

    async def _pick_representative(self, db: AsyncSession, articles: list[Article]) -> Article:
        """Pick the most authoritative article as the event representative."""
        # Fetch source authorship scores
        source_ids = [a.source_id for a in articles]
        result = await db.execute(select(Source).where(Source.id.in_(source_ids)))
        sources = {s.id: s for s in result.scalars().all()}

        # Score each article: authorship_score + importance bonus
        def score_article(a: Article) -> int:
            source_score = sources.get(a.source_id, Source()).authorship_score
            importance_bonus = {"S": 100, "A": 50, "B": 20, "C": 0}.get(
                a.importance_score or "C", 0
            )
            content_bonus = min(
                (a.word_count or 0) // 100, 30
            )  # Up to 30 points for longer content
            return source_score + importance_bonus + content_bonus

        return max(articles, key=score_article)
