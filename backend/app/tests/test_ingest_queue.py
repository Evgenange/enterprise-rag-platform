from types import SimpleNamespace
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.app.api import documents as documents_api
from backend.app.db.session import get_db
from backend.app.main import app


def test_ingest_async_enqueues_job_and_returns_202(monkeypatch) -> None:
    document_id = uuid4()

    # Replace the database write with a fake document (no Postgres needed).
    monkeypatch.setattr(
        documents_api.DocumentService,
        "create_document",
        lambda self, payload: SimpleNamespace(id=document_id),
    )

    # Replace the Redis enqueue with a fake that records the call (no Redis needed).
    calls = []

    def fake_enqueue(func, *args, **kwargs):
        calls.append((func, args, kwargs))
        return SimpleNamespace(id="job-123")

    monkeypatch.setattr(documents_api.ingestion_queue, "enqueue", fake_enqueue)

    # The route asks for a DB session; give it a dummy one.
    app.dependency_overrides[get_db] = lambda: None
    try:
        client = TestClient(app)
        response = client.post(
            "/documents/ingest-async",
            json={"title": "Test paper", "source_url": "https://example.com/paper"},
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 202
    body = response.json()
    assert body["status"] == "queued"
    assert body["job_id"] == "job-123"

    assert len(calls) == 1
    func, args, kwargs = calls[0]
    assert func == "backend.app.workers.ingestion_worker.run_document_ingestion"
    assert args == (str(document_id),)
    assert kwargs["job_timeout"] == 600