from pydantic import BaseModel, Field


class ChatRequest(BaseModel):

    message: str = Field(
        min_length=1,
        max_length=2000
    )


class ChatMetrics(BaseModel):

    total_time: float
    load_time: float
    input_tokens: int
    output_tokens: int
    tokens_per_second: float


class ChatResponse(BaseModel):

    response: str
    model: str
    metrics: ChatMetrics
    done_reason: str | None = None