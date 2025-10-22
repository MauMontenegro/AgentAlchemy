"""Agent factory for creating agent instances."""

from typing import Dict, Any, Optional, Type

from .agent import BaseAgent


class AgentFactory:
    """Factory for creating agent instances."""
    
    _agents: Dict[str, Type[BaseAgent]] = {}
    
    @classmethod
    def register_agent(cls, name: str, agent_class: Type[BaseAgent]) -> None:
        """Register an agent class."""
        cls._agents[name] = agent_class
    
    @classmethod
    def create_agent(cls, name: str, config: Optional[Dict[str, Any]] = None) -> BaseAgent:
        """Create an agent instance."""
        if name not in cls._agents:
            raise ValueError(f"Unknown agent type: {name}")
        
        agent_class = cls._agents[name]
        return agent_class(config)
    
    @classmethod
    def list_agents(cls) -> list[str]:
        """List available agent types."""
        return list(cls._agents.keys())