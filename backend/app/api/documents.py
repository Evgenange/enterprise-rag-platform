import logging
from uuid import UUID
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException
from rq import Retry

from backend.app.workers.queue import ingestion_queue
from backend.app.db.session import get_db
from backend.app.models.document import Document
from backend.app.schemas.document import (
    ChunkRead,
    DocumentCreate,
    DocumentIngestResponse,
    DocumentRead,
    DocumentStats,
    DocumentStatus,
)
from backend.app.services.documents import DocumentService
from backend.app.services.ingestion.web_ingestion import WebIngestionService
from backend.app.services.retrieval.chunker import TextChunker

router = APIRouter(prefix="/documents", tags=["documents"])
logger = logging.getLogger(__name__)


@router.post("", response_model=DocumentRead)
def create_document(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
) -> Document:
    service = DocumentService(db)
    return service.create_document(payload)


@router.get("", response_model=list[DocumentRead])
def list_documents(
    db: Session = Depends(get_db),
) -> list[Document]:
    service = DocumentService(db)
    return service.list_documents()


@router.post("/ingest", response_model=DocumentRead)
async def ingest_document(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
) -> Document:
    document_service = DocumentService(db)
    ingestion_service = WebIngestionService()
    chunker = TextChunker()

    document = document_service.create_document(payload)
    logger.info("Starting document ingestion for URL: %s", payload.source_url)

    try:
        page = await ingestion_service.fetch_page(str(payload.source_url))
        chunks = chunker.chunk_text(page["content"])

        await document_service.create_chunks(document, chunks)

        db.refresh(document)

        logger.info(
            "Document indexed successfully: document_id=%s chunks=%s",
            document.id,
            len(chunks),
        )

        return document

    except Exception as exc:
        document.status = "failed"
        db.commit()

        logger.exception(
            "Document ingestion failed: document_id=%s url=%s",
            document.id,
            payload.source_url,
        )

        raise HTTPException(
            status_code=500,
            detail=f"Document ingestion failed: {str(exc)}",
        ) from exc


@router.post(
    "/ingest-async",
    response_model=DocumentIngestResponse,
    status_code=202,
)
def ingest_document_async(
    payload: DocumentCreate,
    db: Session = Depends(get_db),
) -> DocumentIngestResponse:
    document_service = DocumentService(db)
    document = document_service.create_document(payload)

    job = ingestion_queue.enqueue(
        "backend.app.workers.ingestion_worker.run_document_ingestion",
        str(document.id),
        job_timeout=600,
        retry=Retry(max=2, interval=[10, 60]),
    )

    logger.info(
        "Ingestion job queued: document_id=%s job_id=%s",
        document.id,
        job.id,
    )

    return DocumentIngestResponse(
        document_id=document.id,
        job_id=job.id,
        status="queued",
        message="Document ingestion queued.",
    )

@router.get("/stats", response_model=DocumentStats)
def get_stats(
    db: Session = Depends(get_db),
) -> dict:
    service = DocumentService(db)
    return service.get_stats()


@router.get("/{document_id}/status", response_model=DocumentStatus)
def get_document_status(
    document_id: UUID,
    db: Session = Depends(get_db),
) -> DocumentStatus:
    service = DocumentService(db)
    document = service.get_document(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return DocumentStatus(
        id=document.id,
        status=document.status,
    )


@router.get("/{document_id}/chunks", response_model=list[ChunkRead])
def get_document_chunks(
    document_id: UUID,
    db: Session = Depends(get_db),
) -> list:
    service = DocumentService(db)
    return service.get_document_chunks(document_id)


@router.get("/{document_id}", response_model=DocumentRead)
def get_document(
    document_id: UUID,
    db: Session = Depends(get_db),
) -> Document:
    service = DocumentService(db)
    document = service.get_document(document_id)

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return document


@router.delete("/{document_id}")
def delete_document(
    document_id: UUID,
    db: Session = Depends(get_db),
) -> dict[str, str]:
    service = DocumentService(db)
    deleted = service.delete_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found",
        )

    return {"message": "Document deleted successfully"}