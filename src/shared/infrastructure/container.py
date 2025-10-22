from dependency_injector import containers, providers
from langchain_aws import ChatBedrockConverse
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.config import settings


class Container(containers.DeclarativeContainer):
    """Dependency injection container"""
    
    # Configuration
    config = providers.Object(settings)
    
    # Database
    engine = providers.Singleton(
        create_async_engine,
        url=config.provided.database_url,
        echo=config.provided.debug
    )
    
    session_factory = providers.Singleton(
        async_sessionmaker,
        bind=engine,
        expire_on_commit=False
    )
    
    # LLM Client
    llm_client = providers.Singleton(
        ChatBedrockConverse,
        model_id=config.provided.reasoning_model
    )