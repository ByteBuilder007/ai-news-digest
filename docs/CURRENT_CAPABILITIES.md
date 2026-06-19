# 当前能做什么 — 功能清单

## 前提条件

确保服务都在运行：

```bash
# 1. 数据库和 Redis
brew services start postgresql@17 redis

# 2. 确认数据库已初始化
export PYTHONPATH=/Users/wangzhenghao/Downloads/ClaudeCode/news
python3 scripts/init_db.py
```

---

## 1. 抓取新闻

### 从 Hacker News 抓取
```bash
cd /Users/wangzhenghao/Downloads/ClaudeCode/news
export PYTHONPATH=/Users/wangzhenghao/Downloads/ClaudeCode/news
python3 -c "
import asyncio
from backend.db import AsyncSessionLocal
from backend.models.source import Source
from backend.crawler.api import APICrawler
from backend.models.article import Article
from sqlalchemy import select

async def crawl():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Source).where(Source.slug == 'hackernews'))
        source = result.scalar_one()
        
        crawler = APICrawler()
        articles = await crawler.fetch(source)
        
        stored = 0
        for data in articles:
            existing = await db.execute(select(Article).where(Article.url == data['url']))
            if existing.scalar_one_or_none():
                continue
            article = Article(
                source_id=source.id,
                title=data['title'],
                url=data['url'],
                author=data.get('author'),
                published_at=data.get('published_at'),
                language=source.language,
            )
            db.add(article)
            stored += 1
        
        await db.commit()
        print(f'抓取完成: {stored} 条新文章')

asyncio.run(crawl())
"
```

### 从 BBC 抓取（RSS）
```bash
python3 -c "
import asyncio
from backend.db import AsyncSessionLocal
from backend.models.source import Source
from backend.crawler.rss import RSSCrawler
from backend.models.article import Article
from sqlalchemy import select

async def crawl():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Source).where(Source.slug == 'bbc-world'))
        source = result.scalar_one()
        
        crawler = RSSCrawler()
        articles = await crawler.fetch(source)
        
        stored = 0
        for data in articles:
            existing = await db.execute(select(Article).where(Article.url == data['url']))
            if existing.scalar_one_or_none():
                continue
            article = Article(
                source_id=source.id,
                title=data['title'],
                url=data['url'],
                summary=data.get('summary'),
                content=data.get('content'),
                author=data.get('author'),
                published_at=data.get('published_at'),
                image_url=data.get('image_url'),
                language=source.language,
            )
            db.add(article)
            stored += 1
        
        await db.commit()
        print(f'抓取完成: {stored} 条新文章')

asyncio.run(crawl())
"
```

---

## 2. AI 处理新闻

对数据库中未处理的文章进行 AI 分析（需要 DeepSeek API Key 已配置）：

```bash
python3 -c "
import asyncio
from backend.db import AsyncSessionLocal
from backend.models.article import Article
from backend.ai.pipeline import AIPipeline
from sqlalchemy import select

async def process():
    async with AsyncSessionLocal() as db:
        pipeline = AIPipeline()
        
        result = await db.execute(
            select(Article).where(Article.is_processed == False).limit(10)
        )
        articles = result.scalars().all()
        
        print(f'处理 {len(articles)} 篇文章...')
        for article in articles:
            text = article.content or article.summary or article.title
            result = await pipeline.process(text)
            
            article.ai_summary = result.get('summary')
            article.ai_summary_short = result.get('summary_short')
            article.importance_score = result.get('score')
            article.sentiment = result.get('sentiment')
            article.impact_analysis = result.get('impact')
            article.is_processed = True
            
            print(f'  [{result.get(\"score\")}] {article.title[:40]}...')
        
        await db.commit()
        print('完成')

asyncio.run(process())
"
```

**每条文章会得到：**
- 一句话摘要（50字内）
- 深度摘要（200-300字）
- 重要性评分：S/A/B/C
- 情绪判断：bullish_tech / bearish_market / neutral / high_risk
- 影响分析（AI行业/科技股/全球经济/中国）
- 自动分类（AI、科技、金融等）

---

## 3. 生成日报

```bash
python3 -c "
import asyncio
from backend.models.article import Article
from backend.models.base import Base
from backend.models.category import Category
from backend.models.digest import Digest
from backend.models.event import Event
from backend.models.source import Source
from backend.models.user import User
from backend.tasks.digest import generate_daily_digest

async def gen():
    result = await generate_daily_digest()
    print(result)

asyncio.run(gen())
"
```

**输出：** Markdown 格式日报，包含
- S级/A级 分区
- 每条的摘要、影响分析、情绪、来源链接
- 今日分类统计
- 今日情绪概览

---

## 4. 查看日报内容

```bash
python3 -c "
import asyncio
from backend.db import AsyncSessionLocal
from backend.models.digest import Digest
from sqlalchemy import select

async def show():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Digest).order_by(Digest.date.desc()).limit(1))
        digest = result.scalar_one()
        print(digest.content)

asyncio.run(show())
"
```

---

## 5. 启动 API 服务

```bash
# 终端 1：启动 API
export PYTHONPATH=/Users/wangzhenghao/Downloads/ClaudeCode/news
python3 -c "
from backend.models.article import Article
from backend.models.base import Base
from backend.models.category import Category
from backend.models.digest import Digest
from backend.models.event import Event
from backend.models.source import Source
from backend.models.user import User
import uvicorn
from backend.main import app
uvicorn.run(app, host='0.0.0.0', port=8000)
"
```

然后可以在浏览器或终端访问：

```bash
# 健康检查
curl http://localhost:8000/health

# 查看文章列表
curl 'http://localhost:8000/api/v1/articles?limit=5'

# 查看来源列表
curl http://localhost:8000/api/v1/sources

# 查看今天的日报
curl http://localhost:8000/api/v1/digests/today

# API 文档
curl http://localhost:8000/docs
```

---

## 6. 数据库查询

直接用 psql 查询：

```bash
psql -d news_digest -c "
SELECT title, importance_score, sentiment, ai_summary_short
FROM articles
WHERE is_processed = true
ORDER BY importance_score ASC
LIMIT 5;
"
```

---

## 当前限制

| 限制 | 说明 |  workaround |
|------|------|-------------|
| 不能定时自动抓取 | 没有启动 Celery Beat | 手动运行上面的抓取脚本 |
| 分类未写入关联表 | AI 返回了分类但没关联到文章 | 看代码逻辑，不影响日报展示 |
| 没有去重实际运行 | EventAggregator 代码完整但未触发 | 手动触发或先不管（数据量小） |
| 没有 Web 界面 | 只有 API JSON / CLI 输出 | 用 curl 或写简单脚本查看 |
| 不能推送 | Telegram 代码有但未配置 | 用 API 或 CLI 查看替代 |

---

## 一句话总结

**现在你可以：** 手动抓取新闻 → AI 自动分析评分 → 生成高质量日报 → 通过 API 或 CLI 查看。

**还不能：** 定时自动运行、Web 页面查看、推送到手机/邮件。
