from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.models.document import ChatMessage
from backend.app.schemas.chat import (
    ChatHistoryItem,
    ChatRequest,
    ChatResponse,
)
from backend.app.services.generation.rag_pipeline import RAGPipeline

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("/query", response_model=ChatResponse)
async def query_documents(
    payload: ChatRequest,
    db: Session = Depends(get_db),
) -> dict:
    pipeline = RAGPipeline(db)

    result = await pipeline.answer_question(
        question=payload.question,
        top_k=payload.top_k,
    )

    chat_message = ChatMessage(
        question=payload.question,
        answer=result["answer"],
        sources={"items": result["sources"]},
    )

    db.add(chat_message)
    db.commit()

    return result


@router.get("/history", response_model=list[ChatHistoryItem])
def get_chat_history(
    db: Session = Depends(get_db),
) -> list[ChatMessage]:
    return (
        db.query(ChatMessage)
        .order_by(ChatMessage.created_at.desc())
        .limit(50)
        .all()
    )

@router.delete("/history")
def delete_chat_history(
    db: Session = Depends(get_db),
) -> dict[str, str]:
    db.query(ChatMessage).delete()
    db.commit()

    return {"message": "Chat history deleted successfully"}