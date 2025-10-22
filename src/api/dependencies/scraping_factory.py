"""Scraping agent factory for dependency injection."""

from src.agents.scraping.infrastructure.graph.scraping_agent import ScrapingAgent


class ScrapingAgentFactory:
    """Factory for creating Scraping Agent with all dependencies."""
    
    @staticmethod
    def create_agent() -> ScrapingAgent:
        """Create Scraping Agent with all dependencies injected."""
        return ScrapingAgent()