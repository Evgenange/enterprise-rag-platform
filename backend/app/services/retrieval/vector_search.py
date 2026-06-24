from typing import Any

from sqlalchemy.orm import Session, joinedload

from backend.app.models.document import DocumentChunk
from backend.app.services.retrieval.embeddings import EmbeddingService


class VectorSearchService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.embedding_service = EmbeddingService()

    async def search(
        self,
        query: str,
        top_k: int = 5,
        min_score: float = 0.55,
    ) -> list[dict[str, Any]]:
        query_embedding = await self.embedding_service.embed_text(query)

        distance = DocumentChunk.embedding.cosine_distance(query_embedding)

        chunks = (
            self.db.query(DocumentChunk, distance.label("distance"))
            .options(joinedload(DocumentChunk.document))
            .filter(DocumentChunk.embedding.isnot(None))
            .order_by(distance)
            .limit(top_k)
            .all()
        )

        results: list[dict[str, Any]] = []

        for chunk, chunk_distance in chunks:
            score = 1 - float(chunk_distance)

            if score < min_score:
                continue

            results.append(
                {
                    "chunk_id": chunk.id,
                    "document_id": chunk.document_id,
                    "content": chunk.content,
                    "score": round(score, 4),
                    "source_url": chunk.document.source_url if chunk.document else None,
                }
            )

        return results