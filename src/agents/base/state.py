"""Base state classes for LangGraph agents."""

from typing import Dict, Any, Optional
from pydantic import BaseModel


class BaseState(BaseModel):
    """Base state for all agents."""
    
    query: str
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    
    class Config:
        arbitrary_types_allowed = True