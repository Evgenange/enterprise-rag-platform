import asyncio

from backend.app.services.retrieval.embeddings import EmbeddingService


async def main() -> None:
    service = EmbeddingService()

    embedding = await service.embed_text(
        "What is Kubernetes?"
    )

    print(f"Vector length: {len(embedding)}")


if __name__ == "__main__":
    asyncio.run(main())