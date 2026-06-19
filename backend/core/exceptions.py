class NewsDigestError(Exception):
    """Base exception for the application."""

    pass


class CrawlerError(NewsDigestError):
    """Raised when crawling fails."""

    pass


class AIError(NewsDigestError):
    """Raised when AI processing fails."""

    pass


class DedupError(NewsDigestError):
    """Raised when deduplication fails."""

    pass


class ConfigError(NewsDigestError):
    """Raised when configuration is invalid."""

    pass
