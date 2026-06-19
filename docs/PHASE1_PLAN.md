# 第一阶段开发计划

## 时间线：约 2-3 周（按模块逐步交付）

---

## Week 1：基础设施 + 核心骨架

### Day 1-2：项目初始化
- [ ] 创建项目目录结构
- [ ] 配置 Python 虚拟环境 / Poetry
- [ ] Docker + Docker Compose 配置
- [ ] 环境变量配置（Pydantic Settings）
- [ ] 基础日志和错误处理

### Day 3-4：数据库设计 + ORM
- [ ] PostgreSQL schema 设计
- [ ] SQLAlchemy 2.0 模型定义
- [ ] 迁移脚本（Alembic）
- [ ] 基础 CRUD 操作封装

### Day 5-7：爬虫模块
- [ ] RSS 抓取器（feedparser + httpx）
- [ ] Hacker News API 抓取器
- [ ] 来源配置化（YAML/JSON 配置）
- [ ] 限流、重试、缓存机制
- [ ] Celery 定时任务（每 30 分钟抓取）

---

## Week 2：AI 处理 + 去重 + 评分

### Day 8-10：AI 摘要与评分模块
- [ ] LLM 客户端抽象层（支持 OpenAI/Claude/Gemini）
- [ ] Prompt 工程：摘要生成
- [ ] Prompt 工程：重要性评分
- [ ] Prompt 工程：分类与情绪判断
- [ ] 结果解析与结构化输出

### Day 11-12：去重系统
- [ ] 标题相似度算法（Jaccard + Levenshtein）
- [ ] 语义相似度（sentence-transformers embeddings）
- [ ] 事件聚合逻辑
- [ ] pgvector 向量存储集成

### Day 13-14：日报生成
- [ ] 日报模板引擎
- [ ] S/A 级新闻筛选与排序
- [ ] Markdown 格式化输出
- [ ] CLI 命令：`python -m news_digest generate`

---

## Week 3：API + 前端 + 部署

### Day 15-17：FastAPI 后端
- [ ] RESTful API 设计实现
- [ ] 文章列表/详情/筛选接口
- [ ] 日报生成/获取接口
- [ ] 来源管理接口
- [ ] JWT 认证（基础版）
- [ ] API 文档（自动 Swagger）

### Day 18-19：推送系统
- [ ] Telegram Bot（Webhook）
- [ ] 推送队列（Celery）
- [ ] 推送配置管理

### Day 20-21：测试 + 部署
- [ ] 单元测试（pytest）
- [ ] 集成测试
- [ ] Docker 生产配置优化
- [ ] 部署文档
- [ ] 性能基准测试

---

## 模块依赖关系

```
基础设施 (Docker, Config, DB)
    │
    ├──▶ 爬虫模块 (Crawler)
    │       │
    │       ▼
    ├──▶ 去重系统 (Deduplicator)
    │       │
    │       ▼
    ├──▶ AI 处理流水线 (AI Pipeline)
    │       │
    │       ▼
    ├──▶ 日报生成 (Digest Generator)
    │       │
    │       ▼
    ├──▶ FastAPI 服务 (Web API)
    │       │
    │       ▼
    └──▶ 推送系统 (Notifier)
```

## 技术债务控制

| 项 | 策略 |
|----|------|
| 测试 | 核心模块必须有单元测试，集成测试覆盖主要流程 |
| 类型 | 100% 类型注解，mypy 严格模式 |
| 文档 | 每个模块 README + API 文档自动生成 |
| 配置 | 所有可变参数走配置，不写死 |
| 错误 | 所有外部调用有重试和降级 |
