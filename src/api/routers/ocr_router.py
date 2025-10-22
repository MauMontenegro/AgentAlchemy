"""OCR agent API router."""

from typing import List
from fastapi import APIRouter, HTTPException, File, UploadFile
from fastapi.responses import StreamingResponse

from src.api.dependencies.ocr_factory import OCRAgentFactory

router = APIRouter()


@router.post("/extract")
async def ocr_endpoint(files: List[UploadFile] = File(...)):
    """OCR extraction endpoint with streaming response."""
    try:
        if not files:
            raise HTTPException(
                status_code=400, 
                detail="Se requieren archivos para procesar"
            )
        
        # Read file contents
        file_contents = []
        for file in files:
            content = await file.read()
            file_contents.append(content)
        
        # Create OCR agent
        ocr_agent = OCRAgentFactory.create_agent()
        
        # Process files and return stream
        return StreamingResponse(
            ocr_agent.process({"files": file_contents}),
            media_type="text/event-stream",
            headers={
                'Cache-Control': 'no-cache',
                'Connection': 'keep-alive',
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))