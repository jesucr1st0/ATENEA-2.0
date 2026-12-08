import httpx

from fastapi import APIRouter, HTTPException

from app.knowledge.retriever import retriever
from app.services.rag_service import rag_service
from app.schemas.chat import ChatRequest


router = APIRouter(
    prefix="/api/knowledge",
    tags=["Knowledge"]
)


@router.get("/documents")
def documents():

    return {
        "total": len(retriever.documents),
        "documents": retriever.get_documents()
    }


@router.post("/search")
def search(request: ChatRequest):

    results = retriever.search(
        request.message
    )

    return {
        "query": request.message,
        "results": results
    }


@router.post("/ask")
async def ask(request: ChatRequest):

    try:

        return await rag_service.answer(
            request.message
        )

    except httpx.ConnectError:

        raise HTTPException(
            status_code=503,
            detail="Ollama no está disponible."
        )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="Tiempo de respuesta excedido."
        )

    except httpx.HTTPStatusError:

        raise HTTPException(
            status_code=502,
            detail="Error al consultar el modelo."
        )