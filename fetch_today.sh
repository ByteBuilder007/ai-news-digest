#!/bin/bash
# ============================================
# 今日新闻抓取 + AI 分析 + 日报生成
# 路演前运行: bash fetch_today.sh
# ============================================
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$SCRIPT_DIR"

echo "========================================"
echo "  今日新闻抓取与分析"
echo "========================================"

# ---- 1. 抓取 ----
echo ""
echo "[1/3] 抓取 13 个新闻源..."
python3 -c "
import asyncio
from datetime import datetime
from backend.db import get_sync_db
from backend.models.source import Source
from backend.models.article import Article
from backend.crawler.rss import RSSCrawler
from backend.crawler.api import APICrawler
from backend.crawler.web import WebCrawler
from sqlalchemy import select

async def crawl_one(source):
    print(f'  {source.name}...', end=' ', flush=True)
    try:
        if source.type == 'rss': articles = await RSSCrawler().fetch(source)
        elif source.type == 'api': articles = await APICrawler().fetch(source)
        elif source.type == 'web': articles = await WebCrawler().fetch(source)
        else: return 0
        stored = 0
        with get_sync_db() as db:
            for data in articles:
                url = str(data['url'])
                if db.execute(select(Article).where(Article.url == url)).scalar_one_or_none():
                    continue
                db.add(Article(
                    source_id=source.id, title=data['title'], url=url,
                    summary=data.get('summary'), content=data.get('content'),
                    author=data.get('author'), published_at=data.get('published_at'),
                    image_url=data.get('image_url'), language=source.language,
                ))
                db.flush(); stored += 1
            source.last_fetched_at = datetime.utcnow()
            db.commit()
        print(f'{stored}篇')
        return stored
    except Exception as e:
        print(f'失败: {e}')
        return 0

async def main():
    with get_sync_db() as db:
        sources = db.execute(select(Source).where(Source.is_active == True)).scalars().all()
    total = 0
    for s in sources:
        total += await crawl_one(s)
    print(f'\n✅ 共抓取 {total} 篇新文章')

asyncio.run(main())
"

# ---- 2. AI 分析 ----
echo ""
echo "[2/3] AI 分析评分..."
python3 -c "
import asyncio
from backend.db import get_sync_db
from backend.models.article import Article
from backend.ai.pipeline import AIPipeline
from sqlalchemy import select

async def main():
    with get_sync_db() as db:
        articles = db.execute(
            select(Article).where(Article.is_processed == False)
        ).scalars().all()

    if not articles:
        print('  没有待处理的文章')
        return

    print(f'  处理 {len(articles)} 篇...')
    pipeline = AIPipeline()
    for i, a in enumerate(articles):
        text = a.content or a.summary or a.title
        try:
            result = await pipeline.process(text)
            with get_sync_db() as db:
                art = db.get(Article, a.id)
                if art:
                    art.ai_summary = result.get('summary')
                    art.ai_summary_short = result.get('summary_short')
                    art.importance_score = result.get('score')
                    art.sentiment = result.get('sentiment')
                    art.impact_analysis = result.get('impact')
                    art.is_processed = True
                    db.commit()
            if (i+1) % 30 == 0:
                print(f'  进度: {i+1}/{len(articles)}')
        except Exception as e:
            print(f'  ❌ {e}')
    print(f'  ✅ 全部完成')

asyncio.run(main())
"

# ---- 3. 生成日报 ----
echo ""
echo "[3/3] 生成日报..."
python3 -c "
import asyncio
from backend.tasks.digest import generate_daily_digest

async def main():
    result = await generate_daily_digest()
    with open('digest_today.md', 'w') as f:
        f.write(result)
    print('  ✅ 日报已保存到 digest_today.md')

asyncio.run(main())
"

echo ""
echo "========================================"
echo "  全部完成！可以开始路演了"
echo "========================================"
