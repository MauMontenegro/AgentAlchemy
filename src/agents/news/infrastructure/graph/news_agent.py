"""News Agent LangGraph implementation."""

from typing import Dict, Any, AsyncGenerator
from langgraph.graph import StateGraph, END, START

from src.agents.base.agent import BaseAgent
from src.agents.base.state import BaseState
from ...application.orchestrators.news_orchestrator import NewsOrchestrator
from src.nodes.research_nodes import (
    articles_text_decision, extract_topics_bias, format_results,
    generate_rss_feed_url, retrieve_articles_metadata,
    retrieve_articles_text, select_top_urls, state_of_art,
    summarize_articles_parallel
)


class NewsState(BaseState):
    """News agent state."""
    
    news_query: str = ""
    max_feed_entries: int = 10
    language: str = "es"
    articles_metadata: list = []
    articles_text: list = []
    summaries: list = []
    analysis: dict = {}
    state_of_art: str = ""
    formatted_result: str = ""


class NewsAgent(BaseAgent):
    """News Agent using LangGraph for workflow orchestration."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.orchestrator = NewsOrchestrator(self.graph)
    
    def _build_graph(self) -> StateGraph:
        """Build the news agent's state graph."""
        workflow = StateGraph(NewsState)
        
        # Add nodes
        workflow.add_node("generate_params", generate_rss_feed_url)
        workflow.add_node("fetch_metadata", retrieve_articles_metadata)
        workflow.add_node("articles_text", retrieve_articles_text)
        workflow.add_node("top_urls", select_top_urls)
        workflow.add_node("summarize", summarize_articles_parallel)
        workflow.add_node("format", format_results)
        workflow.add_node("analysis", extract_topics_bias)
        workflow.add_node("stateofart", state_of_art)
        
        # Define workflow
        workflow.add_edge(START, "generate_params")
        workflow.add_edge("generate_params", "fetch_metadata")
        workflow.add_edge("fetch_metadata", "articles_text")
        workflow.add_conditional_edges(
            "articles_text",
            articles_text_decision,
            {
                "not_enough_articles": "fetch_metadata",
                "enough_articles": "top_urls",
                "END": END
            }
        )
        workflow.add_edge("top_urls", "summarize")
        workflow.add_edge("summarize", "analysis")
        workflow.add_edge("analysis", "stateofart")
        workflow.add_edge("stateofart", "format")
        workflow.add_edge("format", END)
        
        return workflow.compile()
    
    async def process(self, request: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Process news query request."""
        self.validate_request(request, ["news_query"])
        
        # Use orchestrator for processing
        async for chunk in self.orchestrator.process_query(
            request["news_query"], 
            request.get("max_feed_entries", 10)
        ):
            yield chunk