"""Finance Agent LangGraph implementation."""

from typing import Dict, Any, AsyncGenerator
from langgraph.graph import StateGraph

from src.agents.base.agent import BaseAgent
from src.agents.base.state import BaseState
from ...application.orchestrators.finance_orchestrator import FinanceOrchestrator


class FinanceState(BaseState):
    """Finance agent state."""
    
    sql: str = ""
    results: list = []
    response: str = ""


class FinanceAgent(BaseAgent):
    """Finance Agent using LangGraph for workflow orchestration."""
    
    def __init__(self, orchestrator: FinanceOrchestrator, config: Dict[str, Any] = None):
        self.orchestrator = orchestrator
        super().__init__(config)
    
    def _build_graph(self) -> StateGraph:
        """Build the finance agent's state graph."""
        graph = StateGraph(FinanceState)
        
        # Add nodes
        graph.add_node("process_query", self._process_query_node)
        
        # Set entry point
        graph.set_entry_point("process_query")
        
        # Set finish point
        graph.set_finish_point("process_query")
        
        return graph.compile()
    
    async def process(self, request: Dict[str, Any]) -> AsyncGenerator[str, None]:
        """Process finance query request."""
        self.validate_request(request, ["query"])
        
        # Use orchestrator directly for streaming
        async for chunk in self.orchestrator.process_query(request["query"]):
            yield chunk
    
    async def _process_query_node(self, state: FinanceState) -> FinanceState:
        """Process query node for LangGraph."""
        # This is used when running through LangGraph workflow
        # For streaming responses, we use the orchestrator directly
        return state