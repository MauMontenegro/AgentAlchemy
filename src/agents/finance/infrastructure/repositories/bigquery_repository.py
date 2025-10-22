"""BigQuery repository implementation."""

import json
from datetime import datetime
from typing import Any, Dict, List

from google.cloud import bigquery
from langchain_aws import ChatBedrockConverse

from ...domain.repositories.query_repository import QueryRepository


class BigQueryRepository(QueryRepository):
    """BigQuery implementation of query repository."""
    
    def __init__(self, bq_client: bigquery.Client, llm_client: ChatBedrockConverse):
        self.bq_client = bq_client
        self.llm_client = llm_client
    
    async def execute_sql(self, sql: str) -> List[Dict[str, Any]]:
        """Execute SQL query and return results."""
        query_job = self.bq_client.query(sql)
        results = query_job.result()
        return [dict(row) for row in results]
    
    async def generate_sql(
        self, 
        query: str, 
        schemas: Dict[str, Any], 
        relationships: Dict[str, Any],
        business_context: Dict[str, Any]
    ) -> str:
        """Generate SQL from natural language query."""
        template = self._get_sql_template()
        prompt = template.format(
            query=query, 
            esquemas=self._format_schemas_for_prompt(schemas),
            relaciones=self._format_relationships_for_prompt(relationships or {}),
            fecha=datetime.now().strftime("%Y-%m-%d"),
            business_context=business_context or ""
        )
        
        response = await self.llm_client.ainvoke(prompt)
        return self._clean_sql(response.content.strip())
    
    async def generate_response(
        self, 
        query: str, 
        sql: str, 
        results: List[Dict[str, Any]]
    ) -> str:
        """Generate natural language response from query results."""
        cleaned_results = self._clean_results_for_llm(results)
        
        template = self._get_response_template()
        formatted_results = json.dumps(cleaned_results[:5], indent=2, ensure_ascii=False) if cleaned_results else "Sin resultados"
        
        prompt = template.format(
            original_query=query,
            sql_query=sql,
            results=formatted_results,
            row_count=len(results)
        )
        
        try:
            response = await self.llm_client.ainvoke(prompt)
            return response.content
        except Exception:
            return self._create_fallback_response(query, results)
    
    def _get_sql_template(self) -> str:
        """Get SQL generation template."""
        return """
        You are a BigQuery SQL expert. Convert natural language questions to valid BigQuery SQL.

        IMPORTANT:
        - Return only the SQL query, no additional explanations
        - Use valid BigQuery syntax
        - If you cannot generate valid SQL, respond "ERROR: Cannot convert this question to SQL"
        - Limit results to maximum 20 rows using LIMIT 20
        - Use EXACTLY the table names specified in relationships
        - Use ONLY field names that appear in the provided schemas
        - Do NOT invent field names, use only those listed in each table
        - Current date is: {fecha}
        
        AVAILABLE TABLES:
        {esquemas}
        
        TABLE RELATIONSHIPS (USE THESE EXACT NAMES):
        {relaciones}
        
        MANDATORY INSTRUCTIONS:
        - Use EXACTLY the table names shown in relationships
        - Use ONLY field names listed in schemas above
        - Do NOT use fields not in the schema list
        - For IngresosClientes use: `sipp-app.Tableros.IgresosClientes`
        - For vis_CarteraClientes use: `sipp-app.Tableros.vis_CarteraClientes`
        - For Vis_Ventas use: `sipp-app.Tableros.Vis_Ventas`
        - Use aliases: v, c, i respectively
        - VALIDATE that each field used exists in corresponding schema

        BUSINESS RULES CONTEXT:
        {business_context}

        User question: {query}
        
        SQL:
        """
    
    def _get_response_template(self) -> str:
        """Get response generation template."""
        return """
        Based on the following SQL query results, provide a clear and useful response to the user.

        Original question: {original_query}
        SQL executed: {sql_query}
        Results obtained: {results}
        Number of rows: {row_count}

        Provide a conversational response that explains the results clearly and professionally.
        """
    
    def _format_schemas_for_prompt(self, schemas: Dict[str, List[Dict]]) -> str:
        """Format schemas for prompt."""
        formatted = []
        for table_name, schema in schemas.items():
            table_info = f"\n{table_name}:\n"
            for field in schema:
                table_info += f"  - {field['name']} ({field['type']}): {field['description']}\n"
            formatted.append(table_info)
        return "\n".join(formatted)
    
    def _format_relationships_for_prompt(self, relationships: Dict) -> str:
        """Format relationships for prompt."""
        if not relationships or 'relationships' not in relationships:
            return "No relationships defined"
        
        formatted = []
        tables_info = relationships.get('tables', {})
        
        for rel in relationships['relationships']:
            from_table = rel['from_table']
            to_table = rel['to_table']
            join_condition = rel['join_condition']
            
            from_full = tables_info.get(from_table, {}).get('full_name', from_table)
            to_full = tables_info.get(to_table, {}).get('full_name', to_table)
            
            formatted.append(f"- {from_table} -> {to_table}: {join_condition}")
            formatted.append(f"  FROM `{from_full}` v LEFT JOIN `{to_full}` {to_table[0].lower()} ON {join_condition}")
        
        return "\n".join(formatted)
    
    def _clean_sql(self, sql: str) -> str:
        """Clean SQL response from LLM."""
        if sql.startswith('```sql'):
            sql = sql.replace('```sql', '').replace('```', '').strip()
        elif sql.startswith('```'):
            sql = sql.replace('```', '').strip()
        return sql
    
    def _clean_results_for_llm(self, results: List[Dict]) -> List[Dict]:
        """Clean results to avoid LLM issues."""
        import datetime
        
        cleaned = []
        for result in results:
            clean_result = {}
            for key, value in result.items():
                if isinstance(value, (datetime.datetime, datetime.date)):
                    clean_result[key] = str(value)
                elif value is None:
                    clean_result[key] = "N/A"
                elif isinstance(value, (int, float, str, bool)):
                    clean_result[key] = value
                else:
                    clean_result[key] = str(value)
            cleaned.append(clean_result)
        return cleaned
    
    def _create_fallback_response(self, query: str, results: List[Dict]) -> str:
        """Create fallback response when LLM fails."""
        if not results:
            return "No se encontraron resultados para tu consulta."
        
        result = results[0]
        response_parts = [f"Encontré {len(results)} resultado(s) para tu consulta: '{query}'"]
        
        # Extract most relevant fields
        key_fields = ['nb_Cliente', 'im_Total', 'nb_Producto', 'fh_movimiento', 'de_Estatus']
        for field in key_fields:
            if field in result and result[field] is not None:
                response_parts.append(f"- {field}: {result[field]}")
        
        return "\n".join(response_parts)