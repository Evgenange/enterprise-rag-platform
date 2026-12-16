import logging
from uuid import UUID

from backend.app.db.session import SessionLocal
from backend.app.models.document import Document
from backend.app.services.documents import DocumentService
from backend.app.services.ingestion.web_ingestion import WebIngestionService
from backend.app.services.retrieval.chunker import TextChunker

logger = logging.getLogger(__name__)


async def process_document_ingestion(document_id: UUID) -> None:
    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if not document:
            logger.error(
                "Document not found for ingestion: document_id=%s",
                document_id,
            )
            return

        document.status = "processing"
        db.commit()

        ingestion_service = WebIngestionService()
        chunker = TextChunker()
        document_service = DocumentService(db)

        page = await ingestion_service.fetch_page(document.source_url)
        chunks = chunker.chunk_text(page["content"])

        await document_service.create_chunks(
            document=document,
            chunks=chunks,
        )

        logger.info(
            "Background ingestion completed: document_id=%s chunks=%s",
            document_id,
            len(chunks),
        )

    except Exception:
        logger.exception(
            "Background ingestion failed: document_id=%s",
            document_id,
        )

        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if document:
            document.status = "failed"
            db.commit()
        raise

    finally:
        db.close()