"""Finance agent API router."""

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from src.api.dependencies.finance_factory import FinanceAgentFactory

router = APIRouter()


class QueryRequest(BaseModel):
    """Finance query request model."""
    query: str


@router.post("/query")
async def query_endpoint(request: QueryRequest):
    """Finance query endpoint with streaming response."""
    try:
        if not request.query:
            raise HTTPException(
                status_code=400, 
                detail="Se requiere una pregunta para continuar"
            )
        
        # Create finance agent
        finance_agent = FinanceAgentFactory.create_agent()
        
        # Process query and return stream
        return StreamingResponse(
            finance_agent.process({"query": request.query}),
            media_type="text/event-stream",
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))