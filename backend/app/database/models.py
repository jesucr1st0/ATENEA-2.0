from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    JSON
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database.connection import Base


class AgentExecution(Base):

    __tablename__ = "agent_executions"

    thread_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    message: Mapped[str] = mapped_column(Text)

    response: Mapped[str] = mapped_column(
        Text,
        default=""
    )

    intent: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    status: Mapped[str] = mapped_column(
        String(50),
        index=True
    )

    routing_method: Mapped[str | None] = mapped_column(
        String(30),
        nullable=True
    )

    sources: Mapped[list] = mapped_column(
        JSON,
        default=list
    )

    retrieval: Mapped[list] = mapped_column(
        JSON,
        default=list
    )

    tools_used: Mapped[list] = mapped_column(
        JSON,
        default=list
    )

    trace: Mapped[list] = mapped_column(
        JSON,
        default=list
    )

    metrics: Mapped[dict] = mapped_column(
        JSON,
        default=dict
    )

    tool_result: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    approved: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True
    )

    sensitive_executed: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    abstained: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True
    )

    elapsed_seconds: Mapped[float] = mapped_column(
        Float,
        default=0.0
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )