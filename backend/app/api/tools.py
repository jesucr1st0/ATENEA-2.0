from fastapi import APIRouter

from app.tools.registry import list_tools
from app.tools.calculator import (
    CalculatorArgs,
    calculate
)

from app.schemas.chat import ChatRequest
from app.agents.router import route_query


router = APIRouter(
    prefix="/api",
    tags=["Tools and Intelligence"]
)


@router.get("/tools")
def tools():

    return {
        "tools": list_tools()
    }


@router.post("/tools/calculate")
def calculator(request: CalculatorArgs):

    return calculate(request.expression)


@router.post("/agent/classify")
async def classify(request: ChatRequest):

    return await route_query(request.message)