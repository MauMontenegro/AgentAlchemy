"""Finance query orchestrator - Application layer."""

from typing import AsyncGenerator

from ...domain.entities.query import FinanceQuery
from ...domain.entities.result import QueryResult
from ...domain.repositories.query_repository import QueryRepository
from ...domain.repositories.schema_repository import SchemaRepository
from ...domain.services.business_rules_service import BusinessRulesService
from ...domain.services.intent_analysis_service import IntentAnalysisService
from src.shared.infrastructure.streaming_service import StreamingService


class FinanceOrchestrator:
    """Application service that orchestrates finance query processing."""
    
    def __init__(
        self,
        query_repository: QueryRepository,
        schema_repository: SchemaRepository,
        streaming_service: StreamingService,
        business_rules_service: BusinessRulesService,
        intent_service: IntentAnalysisService
    ):
        self.query_repository = query_repository
        self.schema_repository = schema_repository
        self.streaming_service = streaming_service
        self.business_rules_service = business_rules_service
        self.intent_service = intent_service
    
    async def process_query(self, user_query: str) -> AsyncGenerator[str, None]:
        """Process a complete finance query with streaming response."""
        try:
            # 1. Create domain entity
            query = FinanceQuery.create(user_query)
            
            # 2. Apply business rules
            query = self.business_rules_service.apply_rules(query)
            
            # 3. Get relevant schemas
            relevant_schemas = await self.schema_repository.get_relevant_schemas(
                query.processed_query
            )
            relationships = self.schema_repository.get_table_relationships()
            
            # 4. Generate SQL
            sql = await self.query_repository.generate_sql(
                query.processed_query,
                relevant_schemas,
                relationships,
                query.business_context
            )
            
            # Apply SQL filters from business rules
            if query.sql_filters and "WHERE" in sql:
                sql = sql.replace("WHERE", f"WHERE 1=1 {query.sql_filters} AND")
            elif query.sql_filters:
                sql = sql.rstrip(';') + f" WHERE 1=1 {query.sql_filters};"
            
            # Check for SQL generation errors
            if "ERROR:" in sql:
                async for chunk in self.streaming_service.stream_error(sql):
                    yield chunk
                return
            
            # 5. Fix date extracts for string date fields
            sql = self._fix_date_extracts(sql)
            
            # 6. Execute query
            try:
                results = await self.query_repository.execute_sql(sql)
            except Exception as e:
                error_msg = self._format_execution_error(str(e))
                async for chunk in self.streaming_service.stream_error(error_msg):
                    yield chunk
                return
            
            # 7. Generate response
            response = await self.query_repository.generate_response(
                user_query, sql, results
            )
            
            # 8. Create result entity
            query_result = QueryResult(
                sql=sql,
                data=results,
                response=response
            )
            
            # 9. Stream complete response
            async for chunk in self.streaming_service.stream_query_process(
                user_query, sql, results, response
            ):
                yield chunk
                
        except Exception as e:
            async for chunk in self.streaming_service.stream_error(str(e)):
                yield chunk
    
    def _fix_date_extracts(self, sql: str) -> str:
        """Convert date functions on string fields to valid format."""
        import re

        date_fields = ['fh_Documento', 'fh_Vencimiento', 'fh_Registro']
        
        for field in date_fields:
            # EXTRACT(MONTH FROM field) -> CAST(SUBSTR(field, 6, 2) AS INT64)
            sql = re.sub(
                rf'EXTRACT\(MONTH FROM {field}\)',
                f'CAST(SUBSTR({field}, 6, 2) AS INT64)',
                sql, flags=re.IGNORECASE
            )
            
            # EXTRACT(YEAR FROM field) -> CAST(SUBSTR(field, 1, 4) AS INT64)
            sql = re.sub(
                rf'EXTRACT\(YEAR FROM {field}\)',
                f'CAST(SUBSTR({field}, 1, 4) AS INT64)',
                sql, flags=re.IGNORECASE
            )
        
        return sql
    
    def _format_execution_error(self, error_details: str) -> str:
        """Format database execution errors for user-friendly messages."""
        if "not found" in error_details.lower():
            return f"Error en la consulta: {error_details}. Por favor, verifica los nombres de las columnas o tablas."
        elif "extract" in error_details.lower() and "string" in error_details.lower():
            return "Error: Las fechas están almacenadas como texto. La consulta necesita ser reformulada para trabajar con fechas en formato string."
        elif "invalid" in error_details.lower():
            return f"Consulta inválida: {error_details}. Por favor, reformula tu pregunta."
        else:
            return f"Error en la base de datos: {error_details}"