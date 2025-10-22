"""OCR orchestrator - Application layer."""

from typing import AsyncGenerator, List, Dict, Any

from ...domain.entities.ocr_request import OCRRequest


class OCROrchestrator:
    """Application service that orchestrates OCR processing."""
    
    def __init__(self, ocr_agent_graph):
        self.ocr_agent_graph = ocr_agent_graph
    
    async def process_files(self, files: List[bytes], schema_fields: List[str] = None) -> AsyncGenerator[str, None]:
        """Process OCR files with streaming response."""
        try:
            # 1. Create domain entity
            request = OCRRequest.create(files, schema_fields)
            
            # 2. Prepare state for LangGraph
            initial_state = {
                "files": request.files,
                "schema_fields": request.schema_fields,
                "extracted_text": "",
                "structured": {}
            }
            
            # 3. Execute LangGraph workflow
            final_state = await self.ocr_agent_graph.ainvoke(initial_state)
            
            # 4. Stream the result
            yield f"data: {final_state.get('structured', {})}\n\n"
            yield "data: [DONE]\n\n"
                
        except Exception as e:
            yield f"data: Error processing OCR: {str(e)}\n\n"
            yield "data: [DONE]\n\n"