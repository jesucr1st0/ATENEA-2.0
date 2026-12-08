import httpx

from fastapi import APIRouter, HTTPException

from app.schemas.chat import ChatRequest, ChatResponse
from app.services.llm_service import llm_service


router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):

    try:

        result = await llm_service.generate(
            message=request.message
        )

        return result

    except httpx.ConnectError:

        raise HTTPException(
            status_code=503,
            detail="No fue posible conectar con Ollama."
        )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="El modelo tardó demasiado en responder."
        )

    except httpx.HTTPStatusError:

        raise HTTPException(
            status_code=502,
            detail="Ollama no pudo procesar la solicitud."
        )