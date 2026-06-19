# News Digest — 全球重要新闻整理助手

AI 驱动的高级国际新闻编辑系统。自动抓取、筛选、总结并输出高质量日报。

## 核心特性

- **多源采集**：RSS、API、网页抓取，支持 Reuters、BBC、Hacker News 等
- **AI 智能筛选**：自动评分（S/A/B/C），只输出真正重要的新闻
- **语义去重**：基于文本和向量相似度，100 家媒体报道同一事件只保留一个
- **AI 深度总结**：一句话摘要 + 深度分析 + 影响评估 + 情绪判断
- **自动分类**：AI、科技、金融、地缘政治等 12 个分类
- **日报生成**：Markdown/HTML 双格式输出
- **Telegram 推送**：支持 Bot 推送

## 快速开始

### 1. 环境准备

```bash
# 安装 Poetry
curl -sSL https://install.python-poetry.org | python3 -

# 克隆项目并安装依赖
cd news-digest
poetry install

# 复制环境变量
cp .env.example .env
# 编辑 .env 填入你的 API Keys
```

### 2. Docker 一键启动

```bash
# 启动所有服务（API + Worker + DB + Redis）
docker-compose up -d

# 初始化数据库
docker-compose exec api python scripts/init_db.py
```

### 3. 手动启动（开发）

```bash
# 启动数据库和 Redis
docker-compose up -d db redis

# 激活虚拟环境
poetry shell

# 初始化数据库
python scripts/init_db.py

# 启动 API 服务
uvicorn backend.main:app --reload

# 启动 Celery Worker（另开终端）
celery -A backend.tasks worker --loglevel=info

# 启动 Celery Beat 定时任务（另开终端）
celery -A backend.tasks beat --loglevel=info
```

### 4. 测试抓取

```bash
# 测试 RSS 抓取
python scripts/test_crawl.py rss

# 测试 Hacker News API
python scripts/test_crawl.py hn
```

## API 文档

启动服务后访问：

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health Check: http://localhost:8000/health

## 项目结构

```
news-digest/
├── backend/           # 后端主目录
│   ├── api/v1/       # REST API
│   ├── ai/           # AI 处理模块
│   ├── crawler/      # 爬虫模块
│   ├── dedup/        # 去重系统
│   ├── digest/       # 日报生成
│   ├── models/       # 数据库模型
│   ├── notifier/     # 推送模块
│   ├── schemas/      # Pydantic 模型
│   ├── services/     # 业务逻辑
│   └── tasks/        # Celery 任务
├── scripts/          # 工具脚本
├── tests/            # 测试
├── docs/             # 文档
└── docker/           # Docker 配置
```

## 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | Python 3.11, FastAPI |
| 数据库 | PostgreSQL + pgvector |
| 缓存/队列 | Redis + Celery |
| AI | OpenAI / Claude / Gemini |
| 向量 | sentence-transformers |
| 部署 | Docker, Docker Compose |

## 配置

编辑 `.env` 文件配置以下选项：

```env
# 必需
OPENAI_API_KEY=sk-your-key
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/news_digest
REDIS_URL=redis://localhost:6379/0

# 可选（其他 AI 提供商）
ANTHROPIC_API_KEY=sk-ant-your-key
GOOGLE_API_KEY=your-key

# 可选（推送）
TELEGRAM_BOT_TOKEN=your-bot-token
```

## 开发计划

- **Phase 1** (当前): MVP — 3 个来源、AI 处理、去重、日报、Telegram 推送
- **Phase 2**: Web 前端、邮件推送、Notion 同步、个性化
- **Phase 3**: 趋势发现、关系图谱、AI 晨报、社交媒体监控

## License

MIT
