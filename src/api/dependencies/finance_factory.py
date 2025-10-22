"""Finance agent factory for dependency injection."""

from google.cloud import bigquery
from google.oauth2 import service_account
from langchain_aws import ChatBedrockConverse

from src.agents.finance.infrastructure.graph.finance_agent import FinanceAgent
from src.agents.finance.application.orchestrators.finance_orchestrator import FinanceOrchestrator
from src.agents.finance.infrastructure.repositories.bigquery_repository import BigQueryRepository
from src.agents.finance.infrastructure.repositories.schema_repository_impl import SchemaRepositoryImpl
from src.agents.finance.domain.services.business_rules_service import BusinessRulesService
from src.agents.finance.domain.services.intent_analysis_service import IntentAnalysisService
from src.shared.infrastructure.streaming_service import StreamingService
from src.shared.infrastructure.config_loader import ConfigLoader


class FinanceAgentFactory:
    """Factory for creating Finance Agent with all dependencies."""
    
    @staticmethod
    def create_agent() -> FinanceAgent:
        """Create Finance Agent with all dependencies injected."""
        
        # Create BigQuery client
        bq_client = FinanceAgentFactory._create_bigquery_client()
        
        # Import settings to get REASONING_MODEL
        from src.config import settings
        
        # Create LLM client
        llm_client = ChatBedrockConverse(
            model_id=settings.reasoning_model
        )
        
        # Create repositories
        query_repository = BigQueryRepository(bq_client, llm_client)
        schema_repository = SchemaRepositoryImpl()
        
        # Create services
        streaming_service = StreamingService(chunk_size=20)
        business_rules_service = BusinessRulesService()
        intent_service = IntentAnalysisService(llm_client)
        
        # Create orchestrator
        orchestrator = FinanceOrchestrator(
            query_repository=query_repository,
            schema_repository=schema_repository,
            streaming_service=streaming_service,
            business_rules_service=business_rules_service,
            intent_service=intent_service
        )
        
        # Create agent
        return FinanceAgent(orchestrator)
    
    @staticmethod
    def _create_bigquery_client() -> bigquery.Client:
        """Create BigQuery client using existing configuration."""
        from src.services.bquery_db import BigQueryConfig
        
        config = BigQueryConfig()
        credentials_json = config.get_credentials_dict()
        credentials = service_account.Credentials.from_service_account_info(
            credentials_json,
            scopes=['https://www.googleapis.com/auth/bigquery']
        )
        
        return bigquery.Client(
            credentials=credentials,
            project=credentials_json['project_id']
        )