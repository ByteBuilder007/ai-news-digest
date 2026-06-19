# 当前项目记忆

## 项目概述
News Digest — AI 驱动的全球重要新闻整理助手（Python 3.11 + FastAPI + PostgreSQL + pgvector + Celery + Next.js）

## 当前目标
MVP 100% 完成，Phase 2 部分完成。Docker 全自动运行中。

## 当前状态（2026-05-15 深夜）
- Docker 6 个容器运行中（api/worker/beat/db/redis/flower）
- 定时：30min 抓取 → 35min 去重 → 2h 日报
- 13 个新闻来源、~350 篇文章
- 前端 http://localhost:3000 可访问

## 已完成（本次会话）
- Phase 2: AI 晨报 + AI 趋势发现
- Phase 2: WebCrawler 网页抓取（东方财富/同花顺/华尔街见闻/网易科技）
- Docker async 问题修复（Celery 改同步引擎）
- Docker 自动初始化（entrypoint.sh）
- 邮件推送（SMTP 代码就绪，需配授权码）
- 前端设置页（来源开关 + API Key 配置）
- 前端移动端适配
- 前端双主题（日间/夜间切换）
- 前端可读性优化（灰色对比度提升、最小字号 10→11px）
- 前端导航栏不透明白底
- selection 选中颜色修复
- 项目目录重命名 Claude Code → ClaudeCode（无空格）

## 关键决策
- Celery 用同步 SQLAlchemy 避 Docker asyncpg 冲突
- 认证：JWT（用户端）+ API Key（程序端）
- 去重：处理时生成 embedding → DB 存储
- Docker 不含 sentence-transformers（避 426MB torch），本地完整支持
- config.py 用绝对路径加载 .env
- Reuters RSS 已替换为 The Guardian

## 用户偏好
- 简体中文 | 执行前先解释 | 不存敏感信息 | 不用 Telegram

## 重要路径
- 后端入口：`backend/main.py`
- 前端入口：`frontend/` (Next.js, `npm run dev`)
- Docker 部署：`docker compose up -d`
- E2E 验证：`scripts/verify_e2e.py`
- 邮件测试：`scripts/test_email.py`
- 进度文档：`docs/PROGRESS.md`
- 需求文档：`docs/PRD.md`

## 未完成
- 邮件 SMTP 实际配置（QQ 邮箱开 SMTP 拿授权码）
- 云端部署
- Phase 2：关系图谱、时间线、个性化

## 最近更新时间
2026-05-15 深夜
