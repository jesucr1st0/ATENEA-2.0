from fastapi import APIRouter, HTTPException, Query

from app.database.repository import audit_repository


router = APIRouter(
    prefix="/api/audit",
    tags=["Audit"]
)


def serialize_execution(item):

    return {
        column.name: getattr(item, column.name)
        for column in item.__table__.columns
    }


@router.get("/history")
async def get_history(
    limit: int = Query(default=50, ge=1, le=200)
):

    executions = await audit_repository.get_history(limit)

    return {
        "total": len(executions),
        "executions": [
            serialize_execution(item)
            for item in executions
        ]
    }


@router.get("/execution/{thread_id}")
async def get_execution(thread_id: str):

    execution = await audit_repository.get_execution(
        thread_id
    )

    if execution is None:

        raise HTTPException(
            status_code=404,
            detail="Ejecución no encontrada."
        )

    return serialize_execution(execution)