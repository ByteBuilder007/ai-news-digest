# 全球重要新闻整理助手 — 系统架构设计

## 1. 整体架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              PRESENTATION LAYER                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐    │
│  │   Web App    │  │ Telegram Bot │  │   Email      │  │   Notion     │    │
│  │  (Next.js)   │  │   (Webhook)  │  │  (SMTP/API)  │  │   (API)      │    │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘    │
└─────────┼─────────────────┼─────────────────┼─────────────────┼────────────┘
          │                 │                 │                 │
          └─────────────────┴────────┬────────┴─────────────────┘
                                     │
┌────────────────────────────────────┴────────────────────────────────────────┐
│                              API GATEWAY LAYER                               │
│                         FastAPI + Uvicorn (Python)                           │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │  Routes: /articles, /digest, /sources, /categories, /settings, /admin  │ │
│  │  Auth: JWT + API Key                                                    │ │
│  │  Rate Limit: Redis-backed                                               │ │
│  └────────────────────────────────────────────────────────────────────────┘ │
└────────────────────────────────────┬────────────────────────────────────────┘
                                     │
          ┌──────────────────────────┼──────────────────────────┐
          │                          │                          │
┌─────────▼─────────┐   ┌─────────────▼──────────────┐  ┌───────▼────────┐
│   CORE SERVICES   │   │     BACKGROUND WORKERS      │  │  AI SERVICES   │
│  (FastAPI deps)   │   │      (Celery + Redis)       │  │                │
│                   │   │                             │  │ ┌────────────┐ │
│ ┌─────────────┐   │   │ ┌─────────────────────┐    │  │ │  OpenAI    │ │
│ │ NewsService │   │   │ │  Crawler Worker     │    │  │ │  Claude    │ │
│ │DigestService│   │   │ │  - RSS fetch        │    │  │ │  Gemini    │ │
│ │ScoreService │   │   │ │  - Web scrape       │    │  │ └────────────┘ │
│ │DupeService  │   │   │ │  - API call         │    │  │                │
│ └─────────────┘   │   │ └─────────────────────┘    │  │ ┌────────────┐ │
│                   │   │ ┌─────────────────────┐    │  │ │Embedding   │ │
│ ┌─────────────┐   │   │ │  AI Worker          │    │  │ │Model       │ │
│ │SourceService│   │   │ │  - Summarize        │    │  │ │(Semantic   │ │
│ │UserService  │   │   │ │  - Score            │    │  │ │Deduplication│ │
│ └─────────────┘   │   │ │  - Categorize       │    │  │ └────────────┘ │
└───────────────────┘   │ │  - Sentiment        │    │  └────────────────┘
                        │ └─────────────────────┘    │
                        │ ┌─────────────────────┐    │
                        │ │  Digest Worker      │    │
                        │ │  - Daily digest gen │    │
                        │ │  - Trend analysis   │    │
                        │ └─────────────────────┘    │
                        └────────────────────────────┘
                                     │
                        ┌────────────┴────────────┐
                        │                         │
┌───────────────────────▼────────┐  ┌─────────────▼──────────────┐
│         DATA LAYER             │  │      MESSAGE QUEUE         │
│                                │  │                            │
│  ┌────────────────────────┐   │  │   Redis (Celery Broker +   │
│  │    PostgreSQL          │   │  │   Result Backend + Cache)  │
│  │  - articles            │   │  │                            │
│  │  - digests             │   │  │   Queues:                  │
│  │  - sources             │   │  │   - crawl.rss              │
│  │  - categories          │   │  │   - crawl.web              │
│  │  - events (dedup)      │   │  │   - ai.summarize           │
│  │  - users               │   │  │   - ai.score               │
│  │  - settings            │   │  │   - digest.generate        │
│  └────────────────────────┘   │  │   - notification.send      │
│                                │  │                            │
│  ┌────────────────────────┐   │  └────────────────────────────┘
│  │    Vector Store        │   │
│  │  (pgvector / Chroma)   │   │
│  │  - article embeddings  │   │
│  │  - semantic search     │   │
│  └────────────────────────┘   │
└───────────────────────────────┘
```

## 2. 数据流图

```
┌─────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐
│ Sources │───▶│ Crawler  │───▶│  Store   │───▶│ AI Proc  │───▶│  Digest  │
│(RSS/API)│    │(Celery)  │    │(Raw Art) │    │(Pipeline)│    │(Daily)   │
└─────────┘    └──────────┘    └──────────┘    └──────────┘    └──────────┘
                                               │
                                               ▼
                                        ┌──────────┐
                                        │  Deduplicate  │
                                        │  (Embedding   │
                                        │   + Jaccard)  │
                                        └─────┬────┘
                                              │
                                              ▼
                                        ┌──────────┐
                                        │  Score &    │
                                        │  Categorize │
                                        └──────────┘
```

## 3. 模块职责

| 模块 | 职责 | 技术 |
|------|------|------|
| Crawler | 多源新闻采集（RSS/Web/API） | feedparser, httpx, playwright |
| Deduplicator | 相似标题/内容检测，事件聚合 | sentence-transformers, pgvector |
| AI Pipeline | 摘要、评分、分类、情绪分析 | OpenAI/Claude/Gemini API |
| Scorer | 重要性多维度评分 | LLM + 规则引擎 |
| Digest Generator | 日报生成、趋势总结 | LLM + 模板引擎 |
| Notifier | 多通道推送 | SMTP, Telegram Bot API, Notion API |
| Web API | RESTful API + 管理后台 | FastAPI, SQLAlchemy |
| Web Frontend | 阅读界面 + 管理界面 | Next.js, TailwindCSS |

## 4. 部署架构

```
┌────────────────────────────────────────┐
│           Docker Compose (Dev)          │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ │
│  │   API   │ │ Celery  │ │ Celery  │ │
│  │ Server  │ │ Worker  │ │ Beat    │ │
│  │  :8000  │ │         │ │(Scheduler)│ │
│  └─────────┘ └─────────┘ └─────────┘ │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ │
│  │  Redis  │ │   PG    │ │ Web App │ │
│  │  :6379  │ │  :5432  │ │  :3000  │ │
│  └─────────┘ └─────────┘ └─────────┘ │
└────────────────────────────────────────┘

Production:
- Railway / Render (PaaS)
- AWS ECS / GCP Cloud Run (Container)
- Supabase / Neon (Managed PG)
- Upstash (Managed Redis)

```

## 5. 技术栈总结

| 层级 | 选型 | 理由 |
|------|------|------|
| 语言 | Python 3.11+ | AI生态、async支持、开发效率 |
| Web框架 | FastAPI | 高性能、类型安全、自动文档 |
| 前端 | Next.js 14 (App Router) | SSR、React生态、部署便利 |
| 数据库 | PostgreSQL + pgvector | 关系数据 + 向量检索一体化 |
| 缓存/队列 | Redis | Celery broker、缓存、限流 |
| 任务队列 | Celery + Celery Beat | 成熟、支持定时任务、监控 |
| ORM | SQLAlchemy 2.0 | 类型安全、async支持 |
| 爬虫 | httpx + feedparser + playwright | 覆盖RSS/静态/动态页面 |
| AI SDK | openai, anthropic, google-genai | 多模型支持 |
| 向量 | sentence-transformers + pgvector | 语义去重、相似度计算 |
| 部署 | Docker + Docker Compose | 环境一致、易于迁移 |
| 配置 | Pydantic Settings | 类型安全、环境变量管理 |
| 日志 | structlog | 结构化日志、便于分析 |
| 监控 | Sentry (可选) | 错误追踪 |
