import time
import uuid
import asyncio

from langgraph.types import Command

from app.agents.graph import agent_graph

from app.database.repository import audit_repository

class AgentService:

    def __init__(self):

        self.graph = agent_graph
        self.approval_lock = asyncio.Lock()

    def format_result(
        self,
        result,
        thread_id,
        elapsed
    ):

        interruptions = result.get(
            "__interrupt__", []
        )

        pending = bool(interruptions)

        return {
            "thread_id": thread_id,
            "status": (
                "awaiting_approval"
                if pending
                else result.get("status", "completed")
            ),
            "response": (
                "La acción requiere autorización."
                if pending
                else result.get("response", "")
            ),
            "intent": result.get("intent"),
            "routing_method": result.get(
                "routing_method"
            ),
            "routing_reason": result.get(
                "routing_reason"
            ),
            "sources": result.get("sources", []),
            "retrieval": result.get("retrieval", []),
            "tools_used": result.get("tools_used", []),
            "tool_result": result.get("tool_result"),
            "trace": result.get("trace", []),
            "metrics": result.get("metrics", {}),
            "abstained": result.get("abstained"),
            "approved": result.get("approved"),
            "sensitive_executed": result.get(
                "sensitive_executed", False
            ),
            "approval_request": (
                interruptions[0].value
                if pending else None
            ),
            "elapsed_seconds": round(elapsed, 4)
        }

    async def run(self, message: str):

        start = time.perf_counter()

        thread_id = str(uuid.uuid4())

        config = {
            "configurable": {
                "thread_id": thread_id
            },
            "recursion_limit": 15
        }

        initial_state = {
            "thread_id": thread_id,
            "message": message,
            "trace": [],
            "tools_used": [],
            "sources": [],
            "retrieval": [],
            "approved": None,
            "sensitive_executed": False,
            "status": "running"
        }

        result = await self.graph.ainvoke(
            initial_state,
            config=config
        )

        formatted = self.format_result(
            result,
            thread_id,
            time.perf_counter() - start
        )

        await audit_repository.save_execution(
            result=formatted,
            message=message
        )

        return formatted

    async def approve(
        self,
        thread_id: str,
        approved: bool
    ):

        async with self.approval_lock:

            start = time.perf_counter()

            config = {
                "configurable": {
                    "thread_id": thread_id
                },
                "recursion_limit": 15
            }

            snapshot = await self.graph.aget_state(
                config
            )

            if "approval" not in snapshot.next:

                raise ValueError(
                    "No existe una aprobación pendiente."
                )

            result = await self.graph.ainvoke(
                Command(resume=approved),
                config=config
            )

            formatted = self.format_result(
                result,
                thread_id,
                time.perf_counter() - start
            )

            await audit_repository.save_execution(
                result=formatted
            )

            return formatted


agent_service = AgentService()