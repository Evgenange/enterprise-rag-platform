import httpx

from backend.app.core.config import get_settings

settings = get_settings()


class EmbeddingService:
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url
        self.model = settings.embedding_model

    async def embed_text(
        self,
        text: str,
    ) -> list[float]:
        async with httpx.AsyncClient(timeout=120) as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model,
                    "prompt": text,
                },
            )

        response.raise_for_status()

        data = response.json()

        return data["embedding"]