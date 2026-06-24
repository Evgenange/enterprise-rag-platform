from uuid import UUID

from pydantic import BaseModel,Field


class SearchRequest(BaseModel):
    query: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=20)
    min_score: float = Field(default=0.55, ge=0.0, le=1.0)


class SearchResult(BaseModel):
    chunk_id: UUID
    document_id: UUID
    content: str
    score: float
    source_url: str | None = None