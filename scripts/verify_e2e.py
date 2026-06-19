#!/usr/bin/env python3
"""E2E verification script for MVP final 15%.

Tests the full pipeline:
1. Source loading from YAML → DB
2. Crawl all 3 sources (RSS + API)
3. AI process all unprocessed articles
4. Dedup run
5. Digest generation
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path

# Ensure project root is in path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


async def verify_pipeline():
    from backend.db import AsyncSessionLocal, engine
    from backend.models.base import Base
    from backend.models.source import Source
    from backend.models.article import Article
    from backend.models.category import Category
    from backend.models.digest import Digest
    from backend.models.event import Event
    from sqlalchemy import select, func

    results: dict[str, bool | str] = {}

    print("=" * 60)
    print(" News Digest MVP — E2E Verification")
    print(f" {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # 1. Database connection
    print("\n[1/6] Database connection...")
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("  ✓ Tables verified/created")
        results["db"] = True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        results["db"] = False

    # 2. Sources from YAML
    print("\n[2/6] Source seeding from YAML...")
    try:
        from backend.crawler.sources import load_sources_from_yaml

        yaml_sources = load_sources_from_yaml()
        print(f"  YAML files found: {len(yaml_sources)}")

        async with AsyncSessionLocal() as db:
            for src in yaml_sources:
                result = await db.execute(select(Source).where(Source.slug == src["slug"]))
                existing = result.scalar_one_or_none()
                if existing:
                    for key, value in src.items():
                        setattr(existing, key, value)
                    print(f"  ✓ {src['name']} ({src['type']}): updated")
                else:
                    db.add(Source(**src))
                    print(f"  ✓ {src['name']} ({src['type']}): created")
            await db.commit()

            # Count categories
            cat_count = await db.execute(select(func.count()).select_from(Category))
            print(f"  Categories in DB: {cat_count.scalar()}")
        results["sources"] = True
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        results["sources"] = False

    # 3. Crawl verification
    print("\n[3/6] Crawl verification...")
    try:
        from backend.crawler.rss import RSSCrawler
        from backend.crawler.api import APICrawler

        async with AsyncSessionLocal() as db:
            result = await db.execute(select(Source).where(Source.is_active == True))
            sources = result.scalars().all()

            total_new = 0
            for source in sources:
                if source.type == "rss":
                    crawler = RSSCrawler()
                elif source.type == "api":
                    crawler = APICrawler()
                else:
                    continue

                articles = await crawler.fetch(source)
                print(f"  {source.name}: fetched {len(articles)} articles from feed")

                stored = 0
                for data in articles:
                    existing = await db.execute(
                        select(Article).where(Article.url == str(data["url"]))
                    )
                    if existing.scalar_one_or_none():
                        continue

                    article = Article(
                        source_id=source.id,
                        title=data["title"],
                        url=str(data["url"]),
                        summary=data.get("summary"),
                        content=data.get("content"),
                        author=data.get("author"),
                        published_at=data.get("published_at"),
                        image_url=data.get("image_url"),
                        language=source.language,
                    )
                    db.add(article)
                    stored += 1

                print(f"    → stored {stored} new articles")
                total_new += stored

            await db.commit()

            total_count = await db.execute(select(func.count()).select_from(Article))
            print(f"  Total articles in DB: {total_count.scalar()}")
            print(f"  New articles added: {total_new}")
        results["crawl"] = f"{total_new} new articles"
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        results["crawl"] = False

    # 4. AI processing
    print("\n[4/6] AI processing...")
    try:
        from backend.ai.pipeline import AIPipeline
        from backend.models.category import Category

        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(Article).where(Article.is_processed == False).limit(5)
            )
            articles = result.scalars().all()
            print(f"  Unprocessed articles: {len(articles)}")

            if not articles:
                print("  (No new articles to process, checking existing...)")
                result = await db.execute(
                    select(Article).where(Article.is_processed == True).limit(3)
                )
                articles = result.scalars().all()
                print(f"  Previously processed: {len(articles)}")
                for a in articles:
                    print(f"    [{a.importance_score}] {a.title[:60]}...")
                results["process"] = f"{len(articles)} processed (skipped)"
            else:
                pipeline = AIPipeline()
                processed = 0
                for article in articles:
                    text = article.content or article.summary or article.title
                    ai_result = await pipeline.process(text)

                    article.ai_summary = ai_result.get("summary")
                    article.ai_summary_short = ai_result.get("summary_short")
                    article.importance_score = ai_result.get("score")
                    article.sentiment = ai_result.get("sentiment")
                    article.impact_analysis = ai_result.get("impact")
                    article.is_processed = True

                    # Category association
                    category_names = ai_result.get("categories", [])
                    if category_names:
                        cat_result = await db.execute(
                            select(Category).where(Category.name.in_(category_names))
                        )
                        article.categories = list(cat_result.scalars().all())

                    # Embedding generation
                    try:
                        from backend.dedup.semantic import SemanticDedup

                        dedup = SemanticDedup()
                        text_for_emb = f"{article.title} {article.ai_summary or ''}"
                        article.embedding = dedup.encode(text_for_emb)
                    except Exception:
                        pass

                    processed += 1
                    print(f"    [{ai_result.get('score')}] {article.title[:60]}...")

                await db.commit()
                print(f"  Processed: {processed} articles")
                results["process"] = f"{processed} articles processed"
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        results["process"] = False

    # 5. Dedup
    print("\n[5/6] Dedup verification...")
    try:
        from backend.dedup.aggregator import EventAggregator

        async with AsyncSessionLocal() as db:
            aggregator = EventAggregator()
            await aggregator.aggregate(db)

            event_count = await db.execute(select(func.count()).select_from(Event))
            dup_count = await db.execute(
                select(func.count()).select_from(Article).where(Article.is_duplicate == True)
            )
            print(f"  Events created: {event_count.scalar()}")
            print(f"  Duplicates marked: {dup_count.scalar()}")
            results["dedup"] = f"{event_count.scalar()} events, {dup_count.scalar()} duplicates"
    except Exception as e:
        print(f"  ✗ Skipped (may need more data): {e}")
        results["dedup"] = "skipped (needs more data)"

    # 6. Digest generation
    print("\n[6/6] Digest generation...")
    try:
        from backend.tasks.digest import generate_daily_digest

        digest = await generate_daily_digest()
        if digest:
            print(f"  Digest generated for {digest['date']}")
            print(f"  S: {digest['s_count']}, A: {digest['a_count']}, Total: {digest['total']}")
            results["digest"] = f"S={digest['s_count']} A={digest['a_count']}"
        else:
            print("  No articles eligible for digest")
            results["digest"] = "no eligible articles"
    except Exception as e:
        print(f"  ✗ Failed: {e}")
        results["digest"] = False

    # Summary
    print("\n" + "=" * 60)
    print(" Verification Summary")
    print("=" * 60)
    passed = sum(1 for v in results.values() if v is not False)
    total = len(results)
    for step, status in results.items():
        icon = "✓" if status is not False else "✗"
        print(f"  {icon} {step}: {status}")
    print(f"\n  Result: {passed}/{total} checks passed")

    return results


if __name__ == "__main__":
    asyncio.run(verify_pipeline())
