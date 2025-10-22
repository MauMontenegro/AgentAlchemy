"""News query domain entity."""

from typing import Dict, Any, Optional, List
from pydantic import BaseModel


class NewsQuery(BaseModel):
    """News query domain entity."""
    
    news_query: str
    max_feed_entries: int = 10
    language: str = "es"
    metadata: Optional[Dict[str, Any]] = None
    
    @classmethod
    def create(cls, news_query: str, max_feed_entries: int = 10) -> "NewsQuery":
        """Create a new news query."""
        return cls(
            news_query=news_query,
            max_feed_entries=max_feed_entries
        )