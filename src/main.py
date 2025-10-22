from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.models.models import Base
from src.routers.auth_route import router as auth_router
from src.routers.contexts import router as context_router
from src.routers.esquemas import router as esquemas_router
from src.api.routers.finance_router import router as finance_router
from src.api.routers.news_router import router as news_router
from src.api.routers.ocr_router import router as ocr_router
from src.routers.rag_agent import router as rag_agent_router
from src.api.routers.scraping_router import router as scraping_router
from src.routers.signup import router as signup_router
from src.routers.users import router as user_router
from src.services.db_connection import engine

load_dotenv()

@asynccontextmanager
async def lifespan(app:FastAPI):
    """Function lifespan."""
    _ = app
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            print("Tablas creadas o verificadas correctamente")
    except Exception as e:
            print(f"Error al crear las tablas de usuarios: {e}")
    yield

app = FastAPI(title="Sistema de Agentes Inteligentes Petroil",version="0.1",lifespan=lifespan)

app.include_router(news_router,prefix="/news",tags=["Agents"])
app.include_router(scraping_router,prefix="/scraping",tags=["Agents"])
app.include_router(ocr_router, prefix="/ocr", tags=["Agents"])
app.include_router(finance_router, prefix="/finance", tags=["Agents"])
app.include_router(user_router,tags=["User"])
app.include_router(auth_router,tags=["Auth"])
app.include_router(signup_router, prefix="/signup",tags=["Sign-Up"])
app.include_router(rag_agent_router, prefix="/ragagent", tags=["Agents"])
app.include_router(context_router,tags=["Context"])
app.include_router(esquemas_router, prefix="/esquemas", tags=["Esquemas"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://saip-petroil.vercel.app",
        "https://saip.grupopetroil.com.mx",
        "http://localhost",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "https://test.saip.petroil.dev"
        "http://localhost:5000",
    ],
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
    allow_credentials = True    
)

@app.get("/")
def init_page():
    """
        Punto de entrada para el backend.
        Determina si el servicio está Online.
    """    
    return {"message":"La plataforma de SAIP se encuentra operativa."}

@app.get("/health")
def health_check():
    """Function health_check."""
    return {"message":"Agente Operativo"}
