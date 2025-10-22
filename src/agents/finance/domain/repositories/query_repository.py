"""Query repository interface."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any

from ..entities.result import QueryResult


class QueryRepository(ABC):
    """Repository interface for query operations."""
    
    @abstractmethod
    async def execute_sql(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results."""
        pass
    
    @abstractmethod
    async def generate_sql(
        self, 
        query: str, 
        schemas: Dict[str, Any], 
        relationships: Dict[str, Any],
        business_context: Dict[str, Any]
    ) -> str:
        """Generate SQL from natural language query."""
        pass
    
    @abstractmethod
    async def generate_response(
        self, 
        query: str, 
        sql: str, 
        results: List[Dict[str, Any]]
    ) -> str:
        """Generate natural language response from query results."""
        pass