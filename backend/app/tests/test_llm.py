import asyncio

from backend.app.services.generation.ollama_llm import (
    OllamaLLMService,
)


async def main() -> None:
    llm = OllamaLLMService()

    answer = await llm.generate(
        "Explain Kubernetes in one sentence."
    )

    print(answer)


if __name__ == "__main__":
    asyncio.run(main())