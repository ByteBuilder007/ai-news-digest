import json
import re
from datetime import datetime

import httpx
from bs4 import BeautifulSoup

from backend.crawler.base import BaseCrawler
from backend.models.source import Source


class WebCrawler(BaseCrawler):
    """Crawler for web pages without RSS feeds. Uses configurable CSS selectors."""

    async def fetch(self, source: Source) -> list[dict]:
        """Fetch articles by parsing HTML from the source URL.

        Source config (JSON) can specify:
          - list_url: URL to scrape (defaults to source.url)
          - article_selector: CSS selector for article links on list page
          - title_selector: CSS selector for title on detail page (optional)
          - content_selector: CSS selector for content on detail page (optional)
          - date_selector: CSS selector for date
          - author_selector: CSS selector for author
          - link_attr: attribute to get URL from (default "href")
          - base_url: prepend to relative URLs
          - fetch_detail: whether to fetch each article's detail page (default false)
          - max_articles: max articles to return (default 30)
        """
        config = self._parse_config(source)
        list_url = config.get("list_url") or str(source.url)
        max_articles = int(config.get("max_articles", 30))

        self.logger.info("web_crawl_start", source=source.name, url=list_url)

        try:
            async with httpx.AsyncClient(
                timeout=30.0,
                follow_redirects=True,
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
                },
            ) as client:
                # Fetch list page
                response = await client.get(list_url)
                response.raise_for_status()

                articles = self._parse_list_page(
                    response.text, source, client, max_articles
                )

                self.logger.info(
                    "web_crawl_done", source=source.name, count=len(articles)
                )
                return articles

        except httpx.HTTPError as e:
            self.logger.error("web_crawl_failed", source=source.name, error=str(e))
            return []

    def _parse_config(self, source: Source) -> dict:
        """Parse source config JSON."""
        if source.config:
            try:
                return json.loads(source.config)
            except json.JSONDecodeError:
                pass
        return {}

    def _parse_list_page(
        self,
        html: str,
        source: Source,
        client: httpx.AsyncClient | None = None,
        max_articles: int = 30,
    ) -> list[dict]:
        """Parse article links from a list/index page."""
        config = self._parse_config(source)
        soup = BeautifulSoup(html, "html.parser")

        article_selector = config.get("article_selector", "a[href]")
        link_attr = config.get("link_attr", "href")
        base_url = config.get("base_url", "")
        fetch_detail = config.get("fetch_detail", False)

        articles = []
        seen_urls = set()

        for element in soup.select(article_selector)[: max_articles * 2]:
            url = element.get(link_attr, "")
            if not url:
                continue

            # Normalize URL
            if url.startswith("/"):
                url = base_url.rstrip("/") + "/" + url.lstrip("/")
            elif not url.startswith("http"):
                url = base_url.rstrip("/") + "/" + url.lstrip("/")

            if url in seen_urls or not url.startswith("http"):
                continue
            seen_urls.add(url)

            title = self.clean_text(element.get_text(strip=True))
            if not self._is_valid_article(title, url):
                continue

            article = {
                "title": title,
                "url": url,
                "summary": None,
                "content": None,
                "author": None,
                "published_at": None,
                "image_url": None,
            }

            articles.append(article)
            if len(articles) >= max_articles:
                break

        return articles

    def _is_valid_article(self, title: str, url: str) -> bool:
        """Filter out navigation links and non-article content."""
        if not title or len(title) < 8:
            return False

        # Skip javascript:, mailto:, anchor-only links
        if any(url.startswith(p) for p in ("javascript:", "mailto:", "tel:", "#")):
            return False

        # Navigation noise phrases (Chinese + English)
        nav_phrases = [
            "关于我们", "联系我们", "用户协议", "隐私政策", "隐私条款",
            "服务条款", "免责声明", "网站地图", "网站导航", "帮助中心",
            "意见反馈", "举报", "投诉", "广告合作", "商务合作",
            "版权所有", "备案", "ICP", "营业执照", "网络文化经营",
            "回到首页", "返回顶部", "刷新", "加载更多", "查看更多",
            "About Us", "Contact", "Privacy", "Terms", "Cookie",
            "投资者关系", "用户体验计划", "不良信息举报", "浙江市场监管",
            "公开课", "云课堂", "地图", "登录", "注册", "退出",
            "客户端下载", "App下载", "扫码下载", "阅读原文",
        ]
        title_lower = title.lower()
        for phrase in nav_phrases:
            if phrase.lower() in title_lower:
                return False

        # Must have at least some Chinese or meaningful content
        has_chinese = any("一" <= c <= "鿿" for c in title)
        has_english = any(c.isalpha() for c in title)
        if not has_chinese and not has_english:
            return False

        return True

    async def _fetch_detail(
        self, url: str, source: Source, client: httpx.AsyncClient
    ) -> dict | None:
        """Fetch and parse a single article detail page."""
        config = self._parse_config(source)
        try:
            response = await client.get(url)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")

            title_sel = config.get("title_selector", "h1")
            content_sel = config.get("content_selector", "article")
            date_sel = config.get("date_selector")
            author_sel = config.get("author_selector")

            title_el = soup.select_one(title_sel)
            content_el = soup.select_one(content_sel)

            title = self.clean_text(title_el.get_text()) if title_el else None
            content = self.clean_text(content_el.get_text()) if content_el else None

            date_str = None
            if date_sel:
                date_el = soup.select_one(date_sel)
                if date_el:
                    date_str = date_el.get("datetime") or date_el.get_text()

            author = None
            if author_sel:
                author_el = soup.select_one(author_sel)
                if author_el:
                    author = self.clean_text(author_el.get_text())

            return {
                "title": title,
                "content": content,
                "published_at": self.parse_date(date_str) if date_str else None,
                "author": author,
            }

        except Exception as e:
            self.logger.warning("detail_fetch_failed", url=url, error=str(e))
            return None
