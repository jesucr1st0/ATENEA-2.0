from sqlalchemy import select

from app.database.connection import AsyncSessionLocal
from app.database.models import AgentExecution


class AuditRepository:

    async def save_execution(
        self,
        result: dict,
        message: str | None = None
    ):

        async with AsyncSessionLocal() as session:

            execution = await session.get(
                AgentExecution,
                result["thread_id"]
            )

            if execution is None:

                if message is None:
                    raise ValueError(
                        "No existe la ejecución original."
                    )

                execution = AgentExecution(
                    thread_id=result["thread_id"],
                    message=message
                )

                session.add(execution)

            execution.response = result.get("response", "")
            execution.intent = result.get("intent")
            execution.status = result.get("status", "unknown")
            execution.routing_method = result.get("routing_method")

            execution.sources = result.get("sources", [])
            execution.retrieval = result.get("retrieval", [])
            execution.tools_used = result.get("tools_used", [])
            execution.trace = result.get("trace", [])
            execution.metrics = result.get("metrics", {})
            execution.tool_result = result.get("tool_result")

            execution.approved = result.get("approved")
            execution.abstained = result.get("abstained")

            execution.sensitive_executed = result.get(
                "sensitive_executed",
                False
            )

            execution.elapsed_seconds = (
                (execution.elapsed_seconds or 0.0)
                + result.get("elapsed_seconds", 0.0)
            )

            await session.commit()


    async def get_history(self, limit: int = 50):

        async with AsyncSessionLocal() as session:

            query = (
                select(AgentExecution)
                .order_by(AgentExecution.created_at.desc())
                .limit(limit)
            )

            result = await session.execute(query)

            return result.scalars().all()


    async def get_execution(self, thread_id: str):

        async with AsyncSessionLocal() as session:

            return await session.get(
                AgentExecution,
                thread_id
            )


audit_repository = AuditRepository()