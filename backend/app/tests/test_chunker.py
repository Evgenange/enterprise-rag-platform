from backend.app.services.retrieval.chunker import TextChunker
from backend.app.core.config import get_settings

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

def test_chunker_keeps_paragraph_boundaries() -> None:
    # Two paragraphs, each ~60% of the chunk size: together too big for one chunk,
    # so the splitter must cut. A correct chunker cuts at the paragraph break.
    size = get_settings().chunk_size
    para_a = ("Alpha sentence. " * (int(size * 0.6) // 16)).strip()
    para_b = ("Beta sentence. " * (int(size * 0.6) // 15)).strip()
    text = f"{para_a}\n\n{para_b}"

    chunks = TextChunker().chunk_text(text)

    assert len(chunks) == 2
    assert not any("Alpha" in c and "Beta" in c for c in chunks)