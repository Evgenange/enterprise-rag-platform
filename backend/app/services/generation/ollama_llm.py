import httpx

from backend.app.core.config import get_settings

settings = get_settings()


class OllamaLLMService:
    def __init__(self) -> None:
        self.base_url = settings.ollama_base_url
        self.model = settings.llm_model

    async def generate(
        self,
        prompt: str,
    ) -> str:
        async with httpx.AsyncClient(timeout=300) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                },
            )

        response.raise_for_status()

        return response.json()["response"]