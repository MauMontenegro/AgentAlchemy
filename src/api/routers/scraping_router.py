"""Scraping agent API router."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.api.dependencies.scraping_factory import ScrapingAgentFactory

router = APIRouter()


class ScrapingRequest(BaseModel):
    """Scraping request model."""
    url: str
    summary_type: str = "simple"


@router.post("/scrape")
async def scraping_endpoint(request: ScrapingRequest):
    """Scraping endpoint with streaming response."""
    try:
        if not request.url:
            raise HTTPException(
                status_code=400, 
                detail="Se requiere una URL para procesar"
            )
        
        # Create scraping agent
        scraping_agent = ScrapingAgentFactory.create_agent()
        
        # Process request and return stream
        return StreamingResponse(
            scraping_agent.process({
                "url": request.url,
                "summary_type": request.summary_type
            }),
            media_type="text/event-stream",
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))