"""Schema repository interface."""

from abc import ABC, abstractmethod
from typing import Dict, Any


class SchemaRepository(ABC):
    """Repository interface for schema operations."""
    
    @abstractmethod
    async def get_relevant_schemas(self, query: str) -> Dict[str, Any]:
        """Get relevant database schemas for query."""
        pass
    
    @abstractmethod
    def get_table_relationships(self) -> Dict[str, Any]:
        """Get table relationships metadata."""
        pass