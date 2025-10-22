"""News orchestrator - Application layer."""

from typing import AsyncGenerator, Dict, Any

from ...domain.entities.news_query import NewsQuery
from ...domain.entities.news_result import NewsResult


class NewsOrchestrator:
    """Application service that orchestrates news processing."""
    
    def __init__(self, news_agent_graph):
        self.news_agent_graph = news_agent_graph
    
    async def process_query(self, user_query: str, max_entries: int = 10) -> AsyncGenerator[str, None]:
        """Process a complete news query with streaming response."""
        try:
            # 1. Create domain entity
            query = NewsQuery.create(user_query, max_entries)
            
            # 2. Prepare state for LangGraph
            initial_state = {
                "news_query": query.news_query,
                "max_feed_entries": query.max_feed_entries,
                "language": query.language,
                "articles_metadata": [],
                "articles_text": [],
                "summaries": [],
                "analysis": {},
                "state_of_art": "",
                "formatted_result": ""
            }
            
            # 3. Execute LangGraph workflow
            final_state = await self.news_agent_graph.ainvoke(initial_state)
            
            # 4. Stream the final result
            yield f"data: {final_state.get('formatted_result', 'No results found')}\n\n"
            yield "data: [DONE]\n\n"
                
        except Exception as e:
            yield f"data: Error processing news query: {str(e)}\n\n"
            yield "data: [DONE]\n\n"