import re

from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.app.core.config import get_settings

settings = get_settings()


class TextChunker:
    def __init__(self) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

    def chunk_text(self, text: str) -> list[str]:
        cleaned_text = self._normalise_whitespace(text)

        if not cleaned_text:
            return []

        return self.splitter.split_text(cleaned_text)

    @staticmethod
    def _normalise_whitespace(text: str) -> str:
        """Tidy whitespace while keeping line and paragraph breaks,
        so the splitter can cut at natural boundaries."""
        text = text.replace("\r\n", "\n")
        text = re.sub(r"[ \t]+", " ", text)    # collapse runs of spaces/tabs
        text = re.sub(r" *\n *", "\n", text)    # trim spaces around line breaks
        text = re.sub(r"\n{3,}", "\n\n", text)  # at most one blank line in a row
        return text.strip()