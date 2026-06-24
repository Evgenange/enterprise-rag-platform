from backend.app.services.retrieval.chunker import TextChunker


def test_chunker_splits_text() -> None:
    chunker = TextChunker()

    text = "Kubernetes Services expose applications running on Pods. " * 100

    chunks = chunker.chunk_text(text)

    assert len(chunks) > 1
    assert all(len(chunk) > 0 for chunk in chunks)


def test_chunker_handles_empty_text() -> None:
    chunker = TextChunker()

    chunks = chunker.chunk_text("")

    assert chunks == []