"""News agent API router."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.api.dependencies.news_factory import NewsAgentFactory

router = APIRouter()


class NewsRequest(BaseModel):
    """News query request model."""
    news_query: str
    max_feed_entries: int = 10


@router.post("/query")
async def news_endpoint(request: NewsRequest):
    """News query endpoint with streaming response."""
    try:
        if not request.news_query:
            raise HTTPException(
                status_code=400, 
                detail="Se requiere una consulta de noticias para continuar"
            )
        
        # Create news agent
        news_agent = NewsAgentFactory.create_agent()
        
        # Process query and return stream
        return StreamingResponse(
            news_agent.process({
                "news_query": request.news_query,
                "max_feed_entries": request.max_feed_entries
            }),
            media_type="text/event-stream",
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))