"""Intent analysis domain service."""

import json
from typing import Dict, List

from langchain_aws import ChatBedrockConverse


class IntentAnalysisService:
    """Domain service for analyzing query intent and determining required tables."""
    
    def __init__(self, llm_client: ChatBedrockConverse):
        self.llm_client = llm_client
    
    async def analyze_intent(
        self, 
        query: str, 
        available_tables: Dict[str, Dict], 
        table_schemas: Dict[str, List[Dict]] = None
    ) -> Dict:
        """Analyze query intent and determine required tables/fields."""
        
        template = self._get_intent_template()
        
        response = await self.llm_client.ainvoke(
            template.format(
                query=query,
                tables_info=self._format_tables_info(available_tables),
                schemas_info=self._format_schemas_info(table_schemas or {})
            )
        )
        
        try:
            clean_response = self._clean_json_response(response.content.strip())
            return json.loads(clean_response)
        except json.JSONDecodeError:
            return self._get_fallback_intent()
    
    def _get_intent_template(self) -> str:
        """Get intent analysis prompt template."""
        return """
        Analyze the following query and determine required tables and fields.

        QUERY: {query}

        AVAILABLE TABLES:
        {tables_info}

        FIELD SCHEMAS:
        {schemas_info}

        Respond ONLY with valid JSON:
        {{
            "required_tables": ["table1", "table2"],
            "primary_intent": "brief_intent_description",
            "required_fields": ["field1", "field2"],
            "confidence": 0.9
        }}

        RULES:
        - Sales/billing/products queries: use Vis_Ventas
        - Balance/portfolio/pending documents: use vis_CarteraClientes  
        - Payments/reconciliations/movements: use IngresosClientes
        - Use only existing field names from schemas
        - Include multiple tables if needed
        - Confidence between 0.0 and 1.0
        """
    
    def _clean_json_response(self, response: str) -> str:
        """Clean LLM response to extract JSON only."""
        if '```json' in response:
            response = response.split('```json')[1].split('```')[0]
        elif '```' in response:
            response = response.split('```')[1].split('```')[0]
        
        start = response.find('{')
        end = response.rfind('}') + 1
        
        if start != -1 and end > start:
            return response[start:end]
        
        return response.strip()
    
    def _format_tables_info(self, tables: Dict[str, Dict]) -> str:
        """Format table information for prompt."""
        formatted = []
        for table_name, table_info in tables.items():
            description = table_info.get('description', 'No description')
            formatted.append(f"- {table_name}: {description}")
        return "\n".join(formatted)
    
    def _format_schemas_info(self, schemas: Dict[str, List[Dict]]) -> str:
        """Format field schemas for prompt."""
        if not schemas:
            return "No schemas available"
        
        formatted = []
        for table_name, fields in schemas.items():
            formatted.append(f"\n{table_name}:")
            for field in fields[:10]:  # Limit to 10 most relevant fields
                formatted.append(f"  - {field['name']} ({field['type']}): {field['description']}")
        return "\n".join(formatted)
    
    def _get_fallback_intent(self) -> Dict:
        """Get fallback intent when parsing fails."""
        return {
            "required_tables": ["Vis_Ventas"],
            "primary_intent": "ventas",
            "required_fields": [],
            "confidence": 0.5
        }