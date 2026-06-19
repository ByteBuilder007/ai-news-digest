# News Digest — AI 全球新闻整理助手

## 启动方式

```bash
# 本机开发模式
cd /Users/wangzhenghao/Downloads/ClaudeCode/news
export PYTHONPATH=$(pwd)

# 后端
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# 前端（另开终端）
cd frontend && npm run dev

# Docker 一键部署
docker compose up -d
```

访问 `http://localhost:3000`

## 技术栈

Python 3.11 + FastAPI + PostgreSQL + pgvector + Redis + Celery + Next.js (React)

## 项目结构

```
backend/
├── api/v1/     # REST API (articles, digests, sources, auth, users)
├── ai/         # OpenAI/DeepSeek/Claude/Gemini 客户端 + Pipeline
├── crawler/    # RSS/API/Web 三种爬虫
├── dedup/      # 文本(Jaccard/Levenshtein) + 语义(Embedding)去重
├── digest/     # 日报生成器 + Markdown/HTML格式化
├── models/     # Article, Source, Category, Event, Digest, User
├── notifier/   # Telegram + Email 推送
├── tasks/      # Celery 任务 (crawl, process, dedup, digest)
└── core/       # 安全, 缓存(Redis), 日志, 异常
frontend/
├── app/        # Next.js App Router (首页/文章列表/详情/来源/设置)
├── components/ # DigestView, ArticleCard, Navigation, ScoreBadge等
└── lib/        # API客户端, 认证, Markdown渲染
```

## 关键决策

- **Celery 任务使用同步 SQLAlchemy**（不是 async），避免 Docker 中 asyncpg greenlet 冲突
- **认证双轨**：JWT（用户端）+ API Key（程序端），SECRET_KEY 作为默认 API Key
- **去重策略**：处理时生成 embedding 存入 DB，去重时优先用已有向量
- **Docker 自动初始化**：entrypoint.sh 等待 DB 就绪 → 启用 vector 扩展 → 建表种子
- **嵌入向量可选**：Docker 不含 sentence-transformers (避 426MB torch)，本地完整支持
- **config.py 用绝对路径加载 .env**：不依赖 CWD
- **Reuters RSS 已失效** → 替换为 The Guardian RSS
- **前端双主题**：CSS 变量驱动，日间/夜间一键切换

## 当前状态

- 13 个新闻来源 (3 英文 + 10 中文)
- ~350 篇 AI 处理文章
- 日报含：S/A 级文章 + AI 晨报 + 趋势分析 + AI 趋势发现 + 风险提示
- Docker 全流程自动化
- 前端 5 页面 + 响应式 + 主题切换

## 用户偏好

- 默认简体中文
- 执行命令/修改文件前解释目的和影响
- 不保存 API Key/token/密码
- 不用 Telegram（在中国）

## 重要路径

- 记忆：`.claude/memory/CURRENT.md`
- E2E脚本：`scripts/verify_e2e.py`
- 邮件测试：`scripts/test_email.py`
- 进度文档：`docs/PROGRESS.md`
- 需求文档：`docs/PRD.md`
