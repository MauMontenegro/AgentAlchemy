from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.config import settings

load_dotenv()

# Use settings from config.py instead of os.getenv directly
db_url = settings.database_url

engine = create_async_engine(db_url, echo=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
