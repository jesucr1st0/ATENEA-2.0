import httpx

from fastapi import APIRouter, HTTPException

from pydantic import (
    BaseModel,
    StrictBool,
    ConfigDict
)

from uuid import UUID

from app.schemas.chat import ChatRequest
from app.services.agent_service import agent_service
from app.agents.graph import agent_graph


router = APIRouter(
    prefix="/api/agent",
    tags=["ATENEA Agent"]
)


class ApprovalRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    thread_id: UUID
    approved: StrictBool


@router.post("/chat")
async def agent_chat(request: ChatRequest):

    try:

        return await agent_service.run(
            request.message
        )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="Tiempo de respuesta excedido."
        )

    except httpx.HTTPError:

        raise HTTPException(
            status_code=502,
            detail="Error de comunicación con Ollama."
        )


@router.post("/approve")
async def approve(request: ApprovalRequest):

    try:

        return await agent_service.approve(
            thread_id=str(request.thread_id),
            approved=request.approved
        )

    except ValueError as error:

        raise HTTPException(
            status_code=409,
            detail=str(error)
        )


@router.get("/graph")
def graph():

    return {
        "mermaid": (
            agent_graph.get_graph().draw_mermaid()
        )
    }