"""Base agent class following Clean Architecture principles."""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, AsyncGenerator

from langgraph.graph import StateGraph

from src.shared.core.logger import get_logger

logger = get_logger(__name__)


class BaseAgent(ABC):
    """Base class for all agents following Clean Architecture."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {}
        self.graph = self._build_graph()
    
    @abstractmethod
    def _build_graph(self) -> StateGraph:
        """Build the agent's LangGraph state graph."""
        pass
    
    @abstractmethod
    async def process(self, request: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Process agent request and return streaming response."""
        pass
    
    def validate_request(self, request: Dict[str, Any], required_keys: list[str]) -> None:
        """Validate required keys in request."""
        missing_keys = [key for key in required_keys if key not in request]
        if missing_keys:
            raise ValueError(f"Missing required request keys: {missing_keys}")