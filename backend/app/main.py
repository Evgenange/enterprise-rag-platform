import logging
import time
from fastapi import FastAPI, Request,Depends
from backend.app.api.chat import router as chat_router
from backend.app.api.documents import router as documents_router
from backend.app.api.search import router as search_router
from backend.app.core.config import get_settings
from backend.app.core.logging import configure_logging
from sqlalchemy.orm import Session
from backend.app.db.session import get_db
from backend.app.services.health import HealthService


configure_logging()

logger = logging.getLogger(__name__)
settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
)


@app.middleware("http")
async def log_requests(
    request: Request,
    call_next,
):
    start_time = time.perf_counter()

    response = await call_next(request)

    duration_ms = (time.perf_counter() - start_time) * 1000

    logger.info(
        "request method=%s path=%s status_code=%s duration_ms=%.2f",
        request.method,
        request.url.path,
        response.status_code,
        duration_ms,
    )

    return response


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "environment": settings.environment,
    }

@app.get("/health/ready")
async def readiness_check(
    db: Session = Depends(get_db),
) -> dict:
    health_service = HealthService(db)

    database_ok = await health_service.check_database()
    ollama_ok = await health_service.check_ollama()

    status = (
        "ready"
        if database_ok and ollama_ok
        else "not_ready"
    )

    return {
        "status": status,
        "database": database_ok,
        "ollama": ollama_ok,
    }

@app.get("/config-test")
async def config_test() -> dict[str, str]:
    return {
        "app_name": settings.app_name,
        "environment": settings.environment,
    }


app.include_router(documents_router)
app.include_router(search_router)
app.include_router(chat_router)