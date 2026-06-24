from redis import Redis
from rq import Queue

from backend.app.core.config import get_settings

settings = get_settings()

redis_connection = Redis.from_url(settings.redis_url)

ingestion_queue = Queue(
    "document-ingestion",
    connection=redis_connection,
)