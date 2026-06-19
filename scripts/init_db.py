#!/usr/bin/env python3
"""Initialize database with default data."""

import asyncio

from backend.config import settings
from backend.crawler.sources import load_sources_from_yaml
from backend.db import AsyncSessionLocal, engine
from backend.models.article import Article
from backend.models.base import Base
from backend.models.category import Category
from backend.models.digest import Digest
from backend.models.event import Event
from backend.models.source import Source
from backend.models.user import User


DEFAULT_CATEGORIES = [
    {"name": "AI", "slug": "ai", "description": "人工智能", "priority": 10},
    {"name": "科技", "slug": "tech", "description": "科技", "priority": 20},
    {"name": "金融", "slug": "finance", "description": "金融", "priority": 20},
    {"name": "地缘政治", "slug": "geopolitics", "description": "地缘政治", "priority": 15},
    {"name": "战争", "slug": "war", "description": "战争冲突", "priority": 10},
    {"name": "中国", "slug": "china", "description": "中国", "priority": 15},
    {"name": "美国", "slug": "us", "description": "美国", "priority": 15},
    {"name": "欧洲", "slug": "europe", "description": "欧洲", "priority": 25},
    {"name": "能源", "slug": "energy", "description": "能源", "priority": 30},
    {"name": "加密货币", "slug": "crypto", "description": "加密货币", "priority": 35},
    {"name": "商业", "slug": "business", "description": "商业", "priority": 25},
    {"name": "创业", "slug": "startup", "description": "创业", "priority": 30},
]


async def init_database():
    """Create tables and seed initial data."""
    print("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created.")

    # Load sources from YAML configuration
    yaml_sources = load_sources_from_yaml()
    print(f"Loaded {len(yaml_sources)} sources from YAML configuration")

    async with AsyncSessionLocal() as db:
        # Seed categories
        print("Seeding categories...")
        for cat_data in DEFAULT_CATEGORIES:
            from sqlalchemy import select
            result = await db.execute(
                select(Category).where(Category.slug == cat_data["slug"])
            )
            if not result.scalar_one_or_none():
                db.add(Category(**cat_data))

        # Seed sources from YAML
        print("Seeding sources from YAML...")
        for src_data in yaml_sources:
            from sqlalchemy import select
            result = await db.execute(
                select(Source).where(Source.slug == src_data["slug"])
            )
            existing = result.scalar_one_or_none()
            if existing:
                # Update existing source with new config
                for key, value in src_data.items():
                    setattr(existing, key, value)
            else:
                db.add(Source(**src_data))

        await db.commit()

    print("Database initialized successfully!")
    print(f"  - {len(DEFAULT_CATEGORIES)} categories")
    print(f"  - {len(yaml_sources)} sources from YAML")


if __name__ == "__main__":
    asyncio.run(init_database())
