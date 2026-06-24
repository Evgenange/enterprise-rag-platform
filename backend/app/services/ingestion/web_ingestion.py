import httpx
import trafilatura


class WebIngestionService:
    async def fetch_page(self, url: str) -> dict[str, str]:
        async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
            response = await client.get(url)

        response.raise_for_status()

        extracted_text = trafilatura.extract(
            response.text,
            include_comments=False,
            include_tables=True,
            favor_precision=True,
        )

        if not extracted_text:
            extracted_text = ""

        metadata = trafilatura.extract_metadata(response.text)

        title = (
            metadata.title
            if metadata and metadata.title
            else "Unknown"
        )

        return {
            "title": title,
            "content": extracted_text,
        }