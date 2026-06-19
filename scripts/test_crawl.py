#!/usr/bin/env python3
"""Test script to run a single crawl and see results."""

import asyncio
import sys

sys.path.insert(0, "/Users/wangzhenghao/Downloads/ClaudeCode/news")

# Import all models to ensure SQLAlchemy registry is complete
from backend.models.article import Article  # noqa: F401
from backend.models.category import Category  # noqa: F401
from backend.models.digest import Digest  # noqa: F401
from backend.models.event import Event  # noqa: F401
from backend.models.source import Source
from backend.models.user import User  # noqa: F401

from backend.crawler.api import APICrawler
from backend.crawler.rss import RSSCrawler


async def test_rss():
    source = Source(
        name="BBC World",
        slug="bbc-world",
        url="http://feeds.bbci.co.uk/news/world/rss.xml",
        type="rss",
        language="en",
    )
    crawler = RSSCrawler()
    articles = await crawler.fetch(source)
    print(f"\nFetched {len(articles)} articles from BBC:\n")
    for i, a in enumerate(articles[:5], 1):
        print(f"{i}. {a['title']}")
        print(f"   URL: {a['url']}")
        print(f"   Published: {a.get('published_at')}")
        print()


async def test_hackernews():
    source = Source(
        name="Hacker News",
        slug="hackernews",
        url="https://hacker-news.firebaseio.com/v0/topstories.json",
        type="api",
        language="en",
    )
    crawler = APICrawler()
    articles = await crawler.fetch(source)
    print(f"\nFetched {len(articles)} articles from HN:\n")
    for i, a in enumerate(articles[:5], 1):
        print(f"{i}. {a['title']}")
        print(f"   URL: {a['url']}")
        print(f"   Score: {a.get('hn_score')} | Comments: {a.get('hn_comments')}")
        print()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test news crawlers")
    parser.add_argument("source", choices=["rss", "hn", "all"], default="all", nargs="?")
    args = parser.parse_args()

    if args.source in ("rss", "all"):
        asyncio.run(test_rss())
    if args.source in ("hn", "all"):
        asyncio.run(test_hackernews())
