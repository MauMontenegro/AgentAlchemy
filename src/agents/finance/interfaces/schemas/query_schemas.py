"""Finance query schemas."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel


class QueryRequest(BaseModel):
    """Finance query request schema."""
    query: str
    context: Optional[Dict[str, Any]] = None


class QueryResponse(BaseModel):
    """Finance query response schema."""
    sql: str
    data: List[Dict[str, Any]]
    response: str
    metadata: Dict[str, Any] = {}