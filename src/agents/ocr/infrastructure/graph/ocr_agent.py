"""OCR Agent LangGraph implementation."""

from typing import Dict, Any, AsyncGenerator, List
from langgraph.graph import StateGraph, END, START

from src.agents.base.agent import BaseAgent
from src.agents.base.state import BaseState
from ...application.orchestrators.ocr_orchestrator import OCROrchestrator
from src.nodes.ocr_nodes import ocr_step, build_pydantic_schema


class OCRState(BaseState):
    """OCR agent state."""
    
    files: List[bytes] = []
    schema_fields: List[str] = []
    extracted_text: str = ""
    structured: dict = {}


class OCRAgent(BaseAgent):
    """OCR Agent using LangGraph for workflow orchestration."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.orchestrator = OCROrchestrator(self.graph)
    
    def _build_graph(self) -> StateGraph:
        """Build the OCR agent's state graph."""
        workflow = StateGraph(OCRState)
        
        # Add nodes
        workflow.add_node("ocr_step", ocr_step)
        workflow.add_node("build_schema", build_pydantic_schema)
        
        # Define workflow
        workflow.add_edge(START, "ocr_step")
        workflow.add_edge("ocr_step", "build_schema")
        workflow.add_edge("build_schema", END)
        
        return workflow.compile()
    
    async def process(self, request: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Process OCR request."""
        self.validate_request(request, ["files"])
        
        # Use orchestrator for processing
        async for chunk in self.orchestrator.process_files(
            request["files"], 
            request.get("schema_fields", [])
        ):
            yield chunk