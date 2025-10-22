"""OCR agent factory for dependency injection."""

from src.agents.ocr.infrastructure.graph.ocr_agent import OCRAgent


class OCRAgentFactory:
    """Factory for creating OCR Agent with all dependencies."""
    
    @staticmethod
    def create_agent() -> OCRAgent:
        """Create OCR Agent with all dependencies injected."""
        return OCRAgent()