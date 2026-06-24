from sqlalchemy.orm import Session

from backend.app.services.generation.ollama_llm import OllamaLLMService
from backend.app.services.retrieval.vector_search import VectorSearchService


class RAGPipeline:
    def __init__(self, db: Session) -> None:
        self.search_service = VectorSearchService(db)
        self.llm_service = OllamaLLMService()

    async def answer_question(
        self,
        question: str,
        top_k: int = 5,
    ) -> dict:
        retrieved_chunks = await self.search_service.search(
            query=question,
            top_k=top_k,
        )

        if not retrieved_chunks:
            return {
                "answer": "I could not find relevant information in the indexed documents.",
                "sources": [],
            }

        context_parts = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            context_parts.append(
                f"""
[Source {index}]
URL: {chunk.get("source_url")}
Score: {chunk.get("score")}
Content:
{chunk.get("content")}
"""
            )

        context = "\n".join(context_parts)

        prompt = f"""
You are an enterprise knowledge assistant.

Answer the user's question naturally and professionally.

Rules:
- Use only information from the provided context.
- Synthesize information from multiple sources.
- Do NOT write "Source 1 says" or "Source 2 says".
- Write a direct answer first.
- Add citations only where relevant using [1], [2], etc.
- If information is missing, say so.
- Keep answers concise.

Context:
{context}

Question:
{question}

Answer:
"""

        answer = await self.llm_service.generate(prompt)

        sources = [
            {
                "source_number": index,
                "chunk_id": str(chunk["chunk_id"]),
                "document_id": str(chunk["document_id"]),
                "source_url": chunk["source_url"],
                "score": chunk["score"],
                "preview": self._clean_preview(chunk["content"]),
            }
            for index, chunk in enumerate(retrieved_chunks, start=1)
        ]

        return {
            "answer": answer.strip(),
            "sources": sources,
        }

    @staticmethod
    def _clean_preview(
        content: str,
        max_length: int = 320,
    ) -> str:
        text = " ".join(content.split())

        sentence_starts = [
            "In ",
            "The ",
            "A ",
            "An ",
            "Kubernetes ",
            "Services ",
            "Service ",
            "For ",
            "You ",
            "This ",
            "Each ",
        ]

        for marker in sentence_starts:
            position = text.find(marker)

            if 0 < position < 120:
                text = text[position:]
                break

        if len(text) <= max_length:
            return text

        preview = text[:max_length].rsplit(" ", 1)[0]

        return f"{preview}..."