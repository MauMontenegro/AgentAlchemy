"""Finance query domain entity."""

from typing import Dict, Any, Optional
from pydantic import BaseModel


class FinanceQuery(BaseModel):
    """Finance query domain entity."""
    
    raw_query: str
    processed_query: str
    business_context: Optional[Dict[str, Any]] = None
    sql_filters: Optional[str] = None
    
    @classmethod
    def create(cls, raw_query: str) -> "FinanceQuery":
        """Create a new finance query."""
        return cls(
            raw_query=raw_query,
            processed_query=raw_query  # Will be processed by business rules
        )