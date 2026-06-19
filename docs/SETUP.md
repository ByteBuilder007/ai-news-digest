# 环境配置指南

## 方案一：Docker（推荐，最简单）

Docker 一键启动 PostgreSQL + Redis + pgvector，与项目 docker-compose.yml 完全配套。

### 1. 安装 Docker Desktop

```bash
# macOS
brew install --cask docker

# 或从官网下载
# https://www.docker.com/products/docker-desktop
```

### 2. 启动服务

```bash
cd /Users/wangzhenghao/Downloads/ClaudeCode/news

# 启动所有服务
docker-compose up -d

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

服务启动后：
- PostgreSQL: localhost:5432
- Redis: localhost:6379
- API: localhost:8000
- Flower (Celery 监控): localhost:5555

### 3. 初始化数据库

```bash
# 安装 Poetry 依赖
poetry install

# 复制环境变量
cp .env.example .env

# 编辑 .env，配置 AI API Key
vim .env

# 初始化数据库（创建表 + 种子数据）
docker-compose exec api python scripts/init_db.py
```

### 4. 验证

```bash
# 测试 API
curl http://localhost:8000/health

# 测试数据库连接
docker-compose exec db psql -U postgres -d news_digest -c "SELECT COUNT(*) FROM sources;"
```

---

## 方案二：Homebrew（macOS 本地）

适合不想用 Docker，想在 macOS 上原生运行。

### 1. 安装 PostgreSQL + pgvector

```bash
# 安装 PostgreSQL
brew install postgresql@15

# 安装 pgvector 扩展
brew install pgvector

# 启动 PostgreSQL 服务
brew services start postgresql@15

# 创建数据库
createdb news_digest

# 启用 pgvector 扩展
psql -d news_digest -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

### 2. 安装 Redis

```bash
brew install redis

# 启动 Redis
brew services start redis

# 验证
redis-cli ping
# 应返回: PONG
```

### 3. 配置环境变量

编辑 `.env`：

```env
DATABASE_URL=postgresql+asyncpg://postgres@localhost:5432/news_digest
DATABASE_URL_SYNC=postgresql://postgres@localhost:5432/news_digest
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/1
CELERY_RESULT_BACKEND=redis://localhost:6379/2

# AI（必填）
OPENAI_API_KEY=sk-your-key
```

### 4. 安装 Python 依赖

```bash
# 安装 Poetry（如果没有）
curl -sSL https://install.python-poetry.org | python3 -

# 安装项目依赖
poetry install

# 激活虚拟环境
poetry shell
```

### 5. 初始化数据库

```bash
python scripts/init_db.py
```

### 6. 启动服务

```bash
# 终端 1: API
uvicorn backend.main:app --reload

# 终端 2: Celery Worker
celery -A backend.tasks worker --loglevel=info

# 终端 3: Celery Beat（定时任务）
celery -A backend.tasks beat --loglevel=info
```

---

## 方案三：托管服务（适合生产）

### PostgreSQL

| 服务 | 免费额度 | 特点 |
|------|----------|------|
| **Supabase** | 500MB | 基于 PostgreSQL，含 pgvector |
| **Neon** | 512MB | Serverless PostgreSQL |
| **Railway** | $5 额度 | 一键部署 |

**Supabase 配置示例：**

1. 注册 https://supabase.com
2. 创建项目，获取 Connection String
3. 在 SQL Editor 中执行：`CREATE EXTENSION IF NOT EXISTS vector;`
4. 编辑 `.env`：

```env
DATABASE_URL=postgresql+asyncpg://postgres:[password]@db.xxx.supabase.co:5432/postgres
```

### Redis

| 服务 | 免费额度 | 特点 |
|------|----------|------|
| **Upstash** | 10K req/day | Serverless Redis |
| **Redis Cloud** | 30MB | 官方托管 |

**Upstash 配置示例：**

1. 注册 https://upstash.com
2. 创建 Redis 数据库，获取 URL
3. 编辑 `.env`：

```env
REDIS_URL=rediss://default:[token]@xxx.upstash.io:6379
CELERY_BROKER_URL=rediss://default:[token]@xxx.upstash.io:6379/0
CELERY_RESULT_BACKEND=rediss://default:[token]@xxx.upstash.io:6379/1
```

---

## 快速选择

| 场景 | 推荐方案 |
|------|----------|
| 本地开发，想最快跑起来 | **Docker** |
| macOS，不想用 Docker | **Homebrew** |
| 部署到云端 | **托管服务 (Supabase + Upstash)** |
| 团队共享开发环境 | **Docker** |
