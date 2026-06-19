import pytest

from backend.crawler.rss import RSSCrawler


class TestRSSCrawler:
    def test_parse_date_iso(self):
        crawler = RSSCrawler()
        result = crawler.parse_date("2024-01-15T10:30:00Z")
        assert result is not None
        assert result.year == 2024

    def test_parse_date_rss(self):
        crawler = RSSCrawler()
        result = crawler.parse_date("Mon, 15 Jan 2024 10:30:00 GMT")
        assert result is not None
        assert result.year == 2024

    def test_clean_text(self):
        crawler = RSSCrawler()
        assert crawler.clean_text("  Hello   World  ") == "Hello World"
        assert crawler.clean_text(None) is None
