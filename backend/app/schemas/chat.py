from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(min_length=3)
    top_k: int = Field(default=5, ge=1, le=10)


class ChatResponse(BaseModel):
    answer: str
    sources: list[dict[str, Any]]


class ChatHistoryItem(BaseModel):
    id: UUID
    question: str
    answer: str
    sources: dict[str, Any]
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }