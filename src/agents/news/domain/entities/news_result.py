"""News result domain entity."""

from typing import List, Dict, Any
from pydantic import BaseModel


class NewsResult(BaseModel):
    """News result domain entity."""
    
    articles_metadata: List[Dict[str, Any]]
    articles_text: List[Dict[str, Any]]
    summaries: List[str]
    analysis: Dict[str, Any]
    state_of_art: str
    formatted_result: str
    
    @property
    def has_articles(self) -> bool:
        """Check if result has articles."""
        return len(self.articles_metadata) > 0