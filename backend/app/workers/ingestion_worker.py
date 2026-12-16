import asyncio
import logging
from uuid import UUID

from backend.app.services.ingestion.jobs import process_document_ingestion
from backend.app.core.logging import configure_logging

configure_logging()
logger = logging.getLogger(__name__)


def run_document_ingestion(document_id: str) -> None:
    logger.info(
        "RQ worker started document ingestion: document_id=%s",
        document_id,
    )

    asyncio.run(
        process_document_ingestion(UUID(document_id))
    )