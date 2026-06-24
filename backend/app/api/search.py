from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.schemas.search import SearchRequest, SearchResult
from backend.app.services.retrieval.vector_search import VectorSearchService

router = APIRouter(prefix="/search", tags=["search"])


@router.post("", response_model=list[SearchResult])
async def semantic_search(
    payload: SearchRequest,
    db: Session = Depends(get_db),
) -> list[dict]:
    service = VectorSearchService(db)

    return await service.search(
        query=payload.query,
        top_k=payload.top_k,
        min_score=payload.min_score,
    )