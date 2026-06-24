from sqlalchemy.orm import Session

from backend.app.models.document import Document, DocumentChunk
from backend.app.schemas.document import DocumentCreate
from backend.app.services.retrieval.embeddings import EmbeddingService
from uuid import UUID
from sqlalchemy import func

class DocumentService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create_document(self, payload: DocumentCreate) -> Document:
        document = Document(
            title=payload.title,
            source_url=str(payload.source_url),
            source_type=payload.source_type,
            status="pending",
        )

        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        return document

    def list_documents(self) -> list[Document]:
        return self.db.query(Document).order_by(Document.created_at.desc()).all()

    async def create_chunks(
        self,
        document: Document,
        chunks: list[str],
    ) -> list[DocumentChunk]:
        embedding_service = EmbeddingService()
        db_chunks: list[DocumentChunk] = []

        for index, chunk in enumerate(chunks):
            embedding = await embedding_service.embed_text(chunk)

            db_chunk = DocumentChunk(
                document_id=document.id,
                chunk_index=index,
                content=chunk,
                embedding=embedding,
                token_count=len(chunk.split()),
                meta={},
            )

            db_chunks.append(db_chunk)

        self.db.add_all(db_chunks)
        document.status = "indexed"
        self.db.commit()

        return db_chunks
    def get_document(
        self,
        document_id: UUID,
    ) -> Document | None:
        return (
            self.db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

    def delete_document(
        self,
        document_id: UUID,
    ) -> bool:
        document = self.get_document(document_id)

        if not document:
            return False

        self.db.delete(document)
        self.db.commit()

        return True

    def get_document_chunks(
        self,
        document_id: UUID,
    ) -> list[DocumentChunk]:
        return (
            self.db.query(DocumentChunk)
            .filter(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
            .all()
        )

    def get_stats(
        self,
    ) -> dict:
        total_documents = (
            self.db.query(func.count(Document.id))
            .scalar()
        )

        total_chunks = (
            self.db.query(func.count(DocumentChunk.id))
            .scalar()
        )

        return {
            "total_documents": total_documents,
            "total_chunks": total_chunks,
        }