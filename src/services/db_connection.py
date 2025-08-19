from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from dotenv import load_dotenv
from src.config import settings

load_dotenv()

# Use settings from config.py instead of os.getenv directly
db_url = settings.database_url

engine = create_async_engine(db_url, echo=True)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)
