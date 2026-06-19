# Ensure all models are registered for SQLAlchemy relationship resolution
from backend.models.base import Base
from backend.models.article import Article
from backend.models.category import Category
from backend.models.digest import Digest
from backend.models.event import Event
from backend.models.source import Source
from backend.models.user import User

__all__ = ["Base", "Article", "Category", "Digest", "Event", "Source", "User"]
