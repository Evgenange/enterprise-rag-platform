import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session

from backend.app.core.config import get_settings


class HealthService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.settings = get_settings()

    async def check_database(self) -> bool:
        try:
            self.db.execute(text("SELECT 1"))
            return True
        except Exception:
            return False

    async def check_ollama(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(
                    f"{self.settings.ollama_base_url}/api/tags"
                )

            return response.status_code == 200

        except Exception:
            return False