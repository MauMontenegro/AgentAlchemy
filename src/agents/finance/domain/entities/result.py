"""Query result domain entity."""

from typing import List, Dict, Any
from pydantic import BaseModel


class QueryResult(BaseModel):
    """Query result domain entity."""
    
    sql: str
    data: List[Dict[str, Any]]
    response: str
    metadata: Dict[str, Any] = {}
    
    @property
    def has_data(self) -> bool:
        """Check if result has data."""
        return len(self.data) > 0