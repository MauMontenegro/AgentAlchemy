from langgraph.graph import END, START, StateGraph

from src.nodes.scrap_news_node import (comparative_articles, scrap_article,
                                       select_summary_type, summarize_article)
from src.schemas.schemas import ScraperAgentState


class ScrapAgent():
    """Class ScrapAgent."""
    def __init__(self):
        """Function __init__."""
        self.state = ScraperAgentState   
        self.graph = self._build_graph()      
    
    def _build_graph(self):
        """Function _build_graph."""
        # Init Agent Graph
        workflow= StateGraph(self.state)        

        # Add Nodes to Graph
        workflow.add_node("scrap",scrap_article)
        workflow.add_node("summarize",summarize_article)
        workflow.add_node("comparative",comparative_articles)

        workflow.add_edge(START,"scrap")
        workflow.add_conditional_edges("scrap",select_summary_type)       
        workflow.add_edge("summarize",END)
        workflow.add_edge("comparative",END)

        return workflow.compile()
    
