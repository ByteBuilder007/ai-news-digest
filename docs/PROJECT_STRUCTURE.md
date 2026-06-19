# 项目目录结构

```
news-digest/
├── .github/
│   └── workflows/
│       └── ci.yml                    # GitHub Actions CI
│
├── alembic/                          # 数据库迁移
│   ├── versions/
│   ├── env.py
│   └── script.py.mako
│
├── backend/                          # 后端主目录
│   ├── __init__.py
│   ├── main.py                       # FastAPI 应用入口
│   ├── config.py                     # Pydantic Settings 配置
│   ├── dependencies.py               # FastAPI 依赖注入
│   │
│   ├── api/                          # API 路由
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── router.py             # v1 路由聚合
│   │   │   ├── articles.py           # 文章 CRUD
│   │   │   ├── digests.py            # 日报生成与获取
│   │   │   ├── sources.py            # 来源管理
│   │   │   └── admin.py              # 管理接口
│   │   └── deps.py                   # 认证依赖
│   │
│   ├── core/                         # 核心逻辑
│   │   ├── __init__.py
│   │   ├── exceptions.py             # 自定义异常
│   │   ├── security.py               # JWT / 密码处理
│   │   └── logging.py                # 结构化日志配置
│   │
│   ├── models/                       # SQLAlchemy 模型
│   │   ├── __init__.py
│   │   ├── base.py                   # 基础模型类
│   │   ├── article.py                # 文章模型
│   │   ├── source.py                 # 来源模型
│   │   ├── digest.py                 # 日报模型
│   │   ├── category.py               # 分类模型
│   │   ├── event.py                  # 事件聚合模型（去重）
│   │   └── user.py                   # 用户模型
│   │
│   ├── schemas/                      # Pydantic 数据模型
│   │   ├── __init__.py
│   │   ├── article.py
│   │   ├── source.py
│   │   ├── digest.py
│   │   ├── category.py
│   │   └── user.py
│   │
│   ├── services/                     # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── article_service.py
│   │   ├── digest_service.py
│   │   ├── source_service.py
│   │   └── user_service.py
│   │
│   ├── crawler/                      # 爬虫模块
│   │   ├── __init__.py
│   │   ├── base.py                   # 基础爬虫类
│   │   ├── rss.py                    # RSS 爬虫
│   │   ├── api.py                    # API 爬虫（HN 等）
│   │   ├── web.py                    # 网页爬虫（Playwright）
│   │   ├── scheduler.py              # 调度器
│   │   └── sources/                  # 来源配置
│   │       ├── reuters.yml
│   │       ├── bbc.yml
│   │       └── hackernews.yml
│   │
│   ├── ai/                           # AI 处理模块
│   │   ├── __init__.py
│   │   ├── client.py                 # LLM 客户端抽象
│   │   ├── prompts/                  # Prompt 模板
│   │   │   ├── summarize.txt
│   │   │   ├── score.txt
│   │   │   ├── categorize.txt
│   │   │   └── sentiment.txt
│   │   ├── pipeline.py               # AI 处理流水线
│   │   └── parser.py                 # 结果解析器
│   │
│   ├── dedup/                        # 去重模块
│   │   ├── __init__.py
│   │   ├── text.py                   # 文本相似度（Jaccard/Levenshtein）
│   │   ├── semantic.py               # 语义相似度（embedding）
│   │   └── aggregator.py             # 事件聚合器
│   │
│   ├── digest/                       # 日报生成模块
│   │   ├── __init__.py
│   │   ├── generator.py              # 日报生成器
│   │   ├── template.py               # 模板引擎
│   │   └── formatter.py              # Markdown / HTML 格式化
│   │
│   ├── notifier/                     # 推送模块
│   │   ├── __init__.py
│   │   ├── base.py                   # 基础推送类
│   │   ├── telegram.py               # Telegram Bot
│   │   └── email.py                  # 邮件推送
│   │
│   └── tasks/                        # Celery 任务
│       ├── __init__.py
│       ├── crawl.py                  # 抓取任务
│       ├── process.py                # AI 处理任务
│       └── digest.py                 # 日报生成任务
│
├── frontend/                         # Next.js 前端（Phase 2）
│   ├── app/
│   ├── components/
│   └── lib/
│
├── tests/                            # 测试
│   ├── __init__.py
│   ├── conftest.py                   # pytest 共享 fixture
│   ├── unit/
│   │   ├── test_crawler.py
│   │   ├── test_dedup.py
│   │   ├── test_ai_pipeline.py
│   │   └── test_scorer.py
│   └── integration/
│       └── test_api.py
│
├── scripts/                          # 脚本工具
│   ├── init_db.py                    # 数据库初始化
│   ├── test_crawl.py                 # 单次抓取测试
│   └── generate_digest.py            # 单次日报生成
│
├── docs/                             # 文档
│   ├── PRD.md                        # 产品需求
│   ├── ARCHITECTURE.md               # 架构设计
│   ├── MVP.md                        # MVP 定义
│   ├── PHASE1_PLAN.md                # 第一阶段计划
│   └── API.md                        # API 文档
│
├── docker/
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── Dockerfile.worker
│
├── docker-compose.yml                # 开发环境编排
├── docker-compose.prod.yml           # 生产环境编排
│
├── pyproject.toml                    # Python 依赖 + 工具配置
├── poetry.lock                       # 锁定依赖版本
├── .env.example                      # 环境变量模板
├── .gitignore
└── README.md                         # 项目说明
```

## 关键设计原则

### 1. 模块化
每个模块（crawler / ai / dedup / digest / notifier）都是独立的，有清晰的接口边界。可以单独测试、替换、扩展。

### 2. 配置驱动
- 新闻来源通过 YAML 配置，新增来源无需改代码
- AI Prompt 通过外部模板文件管理，方便调优
- 评分规则、分类体系通过配置化，灵活调整

### 3. 异步优先
- 爬虫：httpx async
- 数据库：SQLAlchemy async
- API：FastAPI async
- 任务：Celery 异步队列

### 4. 可观测性
- 结构化日志（JSON）
- 任务监控（Flower + Celery）
- 错误追踪（Sentry 集成位预留）
