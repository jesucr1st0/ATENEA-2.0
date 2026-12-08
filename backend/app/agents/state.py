from typing import TypedDict, Annotated, Any
import operator


class AgentState(TypedDict, total=False):

    thread_id: str
    message: str

    intent: str
    routing_method: str
    routing_reason: str

    response: str

    sources: list[dict]
    retrieval: list[dict]

    trace: Annotated[list[dict], operator.add]

    tools_used: Annotated[list[str], operator.add]

    tool_result: dict

    email_args: dict

    approved: bool | None
    sensitive_executed: bool

    abstained: bool | None

    metrics: dict

    status: str
    error: str | None