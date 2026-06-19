# 项目进度对照表

## Phase 1（MVP）— 已完成

### 架构与设计
| 项 | 状态 | 说明 |
|----|------|------|
| 整体架构设计 | 完成 | `docs/ARCHITECTURE.md` |
| MVP 定义 | 完成 | `docs/MVP.md` |
| PRD 需求文档 | 完成 | `docs/PRD.md` |
| 开发计划 | 完成 | `docs/PHASE1_PLAN.md` |
| 项目目录结构 | 完成 | `docs/PROJECT_STRUCTURE.md` |
| 环境配置文档 | 完成 | `docs/SETUP.md` |

### 基础设施
| 项 | 状态 | 说明 |
|----|------|------|
| Python 3.11 + Poetry | 完成 | `pyproject.toml` |
| Docker + Docker Compose | 完成 | `Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml` |
| PostgreSQL 17 + pgvector | 完成 | Homebrew 安装验证通过 |
| Redis 7 | 完成 | Homebrew 安装验证通过 |
| 环境变量配置 | 完成 | `.env` + Pydantic Settings |
| 结构化日志 | 完成 | structlog |
| CI/CD (GitHub Actions) | 完成 | `.github/workflows/ci.yml` |
| Makefile | 完成 | 常用命令快捷方式 |

### 数据库
| 项 | 状态 | 说明 |
|----|------|------|
| 7 个数据模型 | 完成 | Article, Source, Category, Event, Digest, User, Base |
| pgvector 向量字段 | 完成 | 384 维 embedding |
| 外键关系 | 完成 | source, event, article_categories 关联 |
| 索引优化 | 完成 | title, importance_score, published_at, is_processed 等 |
| 数据库初始化脚本 | 完成 | `scripts/init_db.py` |
| Alembic 迁移 | 完成 | `alembic.ini`, `env.py` |
| 种子数据 | 完成 | 12 分类 + 3 来源 |

### API 层
| 项 | 状态 | 说明 |
|----|------|------|
| FastAPI 应用 | 完成 | `backend/main.py` |
| 健康检查 /health | 完成 | 验证通过 |
| 文章列表/详情/更新 | 完成 | `/api/v1/articles` |
| 日报生成/获取 | 完成 | `/api/v1/digests` |
| 来源管理/触发抓取 | 完成 | `/api/v1/sources` |
| Swagger/Redoc 文档 | 完成 | 自动生成 |
| SQLAlchemy 异步会话 | 完成 | asyncpg + SQLAlchemy 2.0 |
| Pydantic Schemas | 完成 | 全模块覆盖 |

### 爬虫模块
| 项 | 状态 | 说明 |
|----|------|------|
| RSS 爬虫 | 完成 | feedparser 解析，支持 RSS/Atom |
| API 爬虫 | 完成 | Hacker News API 实现 |
| 基础爬虫抽象类 | 完成 | `BaseCrawler` |
| 来源配置化 (YAML) | 部分 | 写了 3 个 YAML 文件，代码中硬编码了来源 |
| 并发抓取 | 部分 | HN 用了 asyncio.Semaphore(10) |
| 限流机制 | 未做 | — |
| 重试机制 | 部分 | Celery 任务有 `max_retries` |
| 失败恢复 | 部分 | Celery retry 支持 |

### AI 处理模块
| 项 | 状态 | 说明 |
|----|------|------|
| 多 LLM 客户端抽象 | 完成 | OpenAI / Claude / Gemini |
| DeepSeek 兼容 | 完成 | 通过 base_url 配置验证通过 |
| 一句话摘要 | 完成 | 50 字内，中文 |
| 深度摘要 | 完成 | 发生了什么 + 为什么重要 + 影响 + 后续 |
| 重要性评分 (S/A/B/C) | 完成 | 已验证 |
| 情绪判断 | 完成 | bullish_tech / bearish_market / neutral / high_risk |
| 影响分析 | 完成 | AI行业/科技股/全球经济/中国 |
| 自动分类 | 完成 | 返回分类数组，12 个分类 |
| JSON 模式输出 | 完成 | 结构化解析 |
| Prompt 工程 | 完成 | 中文输出，评分标准明确 |

### 去重系统
| 项 | 状态 | 说明 |
|----|------|------|
| 标题相似度 (Jaccard) | 完成 | 阈值 0.7，单元测试通过 |
| 编辑距离 (Levenshtein) | 完成 | 阈值 0.85 |
| 语义相似度 (Embedding) | 完成 | sentence-transformers, 384维, 阈值 0.88 |
| 事件聚合器 | 完成 | 并查集合并文本+语义结果 |
| 权威来源选择 | 完成 | authorship_score + importance + content length |
| 实际运行验证 | 未做 | 代码完整但未在真实数据上跑过 |

### 日报生成
| 项 | 状态 | 说明 |
|----|------|------|
| Markdown 格式 | 完成 | S/A 分区，含摘要/影响/来源 |
| HTML 格式 | 完成 | markdown 库转换 |
| 分类统计 | 完成 | 今日分类汇总 |
| 情绪概览 | 完成 | 今日情绪统计 |
| CLI 输出 | 完成 | 测试脚本可运行 |
| API 端点 | 完成 | `/api/v1/digests` |
| 实际生成验证 | 完成 | 4 条 A 级日报生成成功 |

### Celery 任务队列
| 项 | 状态 | 说明 |
|----|------|------|
| Celery 配置 | 完成 | Redis 作为 broker/backend |
| 抓取任务 | 完成 | `crawl_source`, `crawl_all_sources` |
| AI 处理任务 | 完成 | `process_article` |
| 日报生成任务 | 完成 | `generate_daily_digest_task` |
| Beat 定时调度 | 完成 | 30分钟抓取 + 1小时日报 |
| Flower 监控 | 完成 | docker-compose 中配置 |

### 推送模块
| 项 | 状态 | 说明 |
|----|------|------|
| API JSON 输出 | 完成 | RESTful API |
| CLI 输出 | 完成 | 测试脚本 |
| Telegram Bot | 完成 | 代码实现，未实际配置测试 |
| 邮件推送 | 未做 | Phase 2 |
| Notion | 未做 | Phase 2 |
| 微信 | 未做 | Phase 3 |

### 测试
| 项 | 状态 | 说明 |
|----|------|------|
| 爬虫单元测试 | 完成 | parse_date, clean_text |
| 去重单元测试 | 完成 | TextDedup (4 passed) |
| ruff lint | 完成 | 全部通过 |
| black format | 完成 | 全部通过 |
| 端到端爬虫测试 | 完成 | HN 30 条 + BBC 45 条 |
| 端到端 AI 测试 | 完成 | DeepSeek 处理 30 条 |
| 端到端日报测试 | 完成 | 生成 4 条 A 级日报 |

---

## MVP 未完成 / 待完善

| 项 | 优先级 | 说明 |
|----|--------|------|
| E2E 验证脚本实际运行 | P1 | `scripts/verify_e2e.py` 已创建，需连接真实 API 运行 |
| 限流中间件 | P2 | 无 |
| 缓存层 | P2 | 无 |
| 邮件推送 | Phase 2 | 代码占位，未实现 |
| Telegram Bot 实际配置 | P2 | 代码实现，未配置 token 测试 |

### 2026-05-14 完成项
| 项 | 说明 |
|----|------|
| 分类与文章多标签关联 | `process.py` 已正确写入 `article_categories` 表 |
| 去重系统 + 嵌入存储 | 处理时生成 embedding 存入 article.embedding，dedup 优先用已有向量 |
| 抓取→处理链 | `crawl_source` 完成后自动触发 `process_article` |
| JWT 认证集成 | articles/digests/sources 路由集成 JWT + API Key 双认证 |
| 用户管理 API | `users.py` CRUD 路由，超管权限控制 |
| Web 前端 | Next.js 前端完成：首页日报、文章列表/详情、来源管理、设置页 |
| 前端代理 | `next.config.js` 已配置 `/api` 代理到 `localhost:8000` |
| E2E 验证脚本 | `scripts/verify_e2e.py` 一键测试全流程 |
| Celery beat 优化 | 调度间隔：crawl 30min → dedup 35min → digest 2h |
| 依赖补全 | `passlib[bcrypt]` 加入 pyproject.toml |

---

## Phase 2（进行中）

| 项 | 状态 |
|----|------|
| Web 页面渲染日报 | 完成（Next.js 前端已实现） |
| 邮件推送 | 未开始 |
| Notion 同步 | 未开始 |
| 个性化推荐 | 未开始 |

## Phase 3（未开始）

| 项 | 状态 |
|----|------|
| AI 趋势发现 | 未开始 |
| 新闻关系图谱 | 未开始 |
| 时间线生成 | 未开始 |
| AI 自动写晨报 | 未开始 |
| 社交媒体监控 (X/Reddit) | 未开始 |
| 多语言翻译 | 未开始 |
| 付费墙绕过 | 未开始 |

---

## 总结

**已完成：MVP 核心功能的 ~95%**
- 架构设计、基础设施、数据库、API、爬虫、AI Pipeline、去重、日报生成全部代码完成
- 端到端流程闭环：抓取 → AI处理(含嵌入) → 去重 → 日报生成
- 分类多标签关联已写入 article_categories 表
- JWT + API Key 双认证已集成到所有路由
- 用户管理 CRUD API 已实现
- Next.js 前端已实现（首页日报/文章列表/详情/来源管理/设置）
- E2E 验证脚本 `scripts/verify_e2e.py` 可一键测试全流程

**待完善：MVP 的 ~5%**
- 限流中间件、缓存层（性能优化，非功能阻塞）
- Telegram Bot 实际配置测试
- E2E 脚本需连接真实 API 运行验证

**Phase 2 进行中**
- Web 前端已完成，其余（邮件推送、Notion、个性化）未开始
