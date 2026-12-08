from pydantic import BaseModel, Field, ConfigDict

from app.knowledge.retriever import retriever


class DocumentSearchArgs(BaseModel):

    model_config = ConfigDict(extra="forbid")

    query: str = Field(
        min_length=3,
        max_length=500
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=5
    )


def search_documents(
    query: str,
    top_k: int = 3
) -> dict:

    args = DocumentSearchArgs(
        query=query,
        top_k=top_k
    )

    results = retriever.search(
        args.query,
        args.top_k
    )

    accepted = [
        item.model_dump()
        for item in results
        if item.accepted
    ]

    rejected = [
        item.model_dump()
        for item in results
        if not item.accepted
    ]

    return {
        "success": bool(accepted),
        "tool": "document_search",
        "query": args.query,
        "accepted": accepted,
        "rejected": rejected
    }