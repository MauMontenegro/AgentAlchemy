"""News agent schemas."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class NewsRequest(BaseModel):
    """News query request schema."""
    news_query: str
    max_feed_entries: Optional[int] = 10
    language: Optional[str] = "es"


class NewsResponse(BaseModel):
    """News query response schema."""
    articles_metadata: List[Dict[str, Any]]
    summaries: List[str]
    analysis: Dict[str, Any]
    state_of_art: str
    formatted_result: str