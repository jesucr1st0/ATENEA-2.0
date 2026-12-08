import httpx

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.chat import router as chat_router
from app.api.knowledge import router as knowledge_router
from app.api.tools import router as tools_router
from app.api.agent import router as agent_router
from app.api.audit import router as audit_router

from contextlib import asynccontextmanager

from app.database.connection import init_db, engine



@asynccontextmanager
async def lifespan(app: FastAPI):

    await init_db()

    print("Base de datos ATENEA inicializada.")

    try:
        yield
    finally:
        await engine.dispose()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(chat_router)
app.include_router(knowledge_router)
app.include_router(tools_router)
app.include_router(agent_router)
app.include_router(audit_router)

@app.get("/")
async def root():

    return {
        "project": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "author": "Jesus David Milian Saza",
        "status": "running"
    }


@app.get("/api/health")
async def health():

    try:

        async with httpx.AsyncClient(timeout=5) as client:

            response = await client.get(
                f"{settings.OLLAMA_URL}/api/tags"
            )

            response.raise_for_status()

            models = [
                model["name"]
                for model in response.json().get("models", [])
            ]

        available = settings.OLLAMA_MODEL in models

        return {
            "backend": "online",
            "ollama": "online",
            "model": settings.OLLAMA_MODEL,
            "model_available": available,
            "status": "healthy" if available else "degraded"
        }

    except httpx.HTTPError:

        return {
            "backend": "online",
            "ollama": "offline",
            "model_available": False,
            "status": "degraded"
        }