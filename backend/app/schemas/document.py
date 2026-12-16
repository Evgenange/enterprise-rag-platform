from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, HttpUrl,ConfigDict


class DocumentCreate(BaseModel):
    title: str
    source_url: HttpUrl
    source_type: str = "web"


class DocumentRead(BaseModel):
    id: UUID
    title: str
    source_url: str
    source_type: str
    status: str
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }

class ChunkRead(BaseModel):
    id: UUID
    chunk_index: int
    content: str
    token_count: int

    model_config = ConfigDict(from_attributes=True)

class DocumentStats(BaseModel):
    total_documents: int
    total_chunks:int


class DocumentIngestResponse(BaseModel):
    document_id: UUID
    job_id: str | None = None
    status: str
    message: str

class DocumentStatus(BaseModel):
    id: UUID
    status: str