"""Scraping Agent LangGraph implementation."""

from typing import Dict, Any, AsyncGenerator
from langgraph.graph import StateGraph, END, START

from src.agents.base.agent import BaseAgent
from src.agents.base.state import BaseState
from src.nodes.scrap_news_node import (
    comparative_articles, scrap_article,
    select_summary_type, summarize_article
)


class ScrapingState(BaseState):
    """Scraping agent state."""
    
    url: str = ""
    summary_type: str = "simple"
    scraped_content: str = ""
    summary: str = ""
    comparative_analysis: str = ""


class ScrapingAgent(BaseAgent):
    """Scraping Agent using LangGraph for workflow orchestration."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
    
    def _build_graph(self) -> StateGraph:
        """Build the scraping agent's state graph."""
        workflow = StateGraph(ScrapingState)
        
        # Add nodes
        workflow.add_node("scrap", scrap_article)
        workflow.add_node("summarize", summarize_article)
        workflow.add_node("comparative", comparative_articles)
        
        # Define workflow
        workflow.add_edge(START, "scrap")
        workflow.add_conditional_edges("scrap", select_summary_type)
        workflow.add_edge("summarize", END)
        workflow.add_edge("comparative", END)
        
        return workflow.compile()
    
    async def process(self, request: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Process scraping request."""
        self.validate_request(request, ["url"])
        
        try:
            # Execute LangGraph workflow
            result = await self.graph.ainvoke({
                "url": request["url"],
                "summary_type": request.get("summary_type", "simple")
            })
            
            # Stream the result
            if result.get("summary"):
                yield f"data: {result['summary']}\n\n"
            elif result.get("comparative_analysis"):
                yield f"data: {result['comparative_analysis']}\n\n"
            else:
                yield "data: No content extracted\n\n"
                
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            yield f"data: Error processing scraping: {str(e)}\n\n"
            yield "data: [DONE]\n\n"