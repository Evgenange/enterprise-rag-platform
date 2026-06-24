from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.app.core.config import get_settings

settings = get_settings()


class TextChunker:
    def __init__(self) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=[
                "\n\n",
                "\n",
                ". ",
                " ",
                "",
            ],
        )

    def chunk_text(
        self,
        text: str,
    ) -> list[str]:
        cleaned_text = " ".join(text.split())

        if not cleaned_text:
            return []

        return self.splitter.split_text(cleaned_text)