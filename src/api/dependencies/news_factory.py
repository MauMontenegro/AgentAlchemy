"""News agent factory for dependency injection."""

from src.agents.news.infrastructure.graph.news_agent import NewsAgent


class NewsAgentFactory:
    """Factory for creating News Agent with all dependencies."""
    
    @staticmethod
    def create_agent() -> NewsAgent:
        """Create News Agent with all dependencies injected."""
        return NewsAgent()