import fakeredis.aioredis
from redis.asyncio import Redis
from taskiq import AsyncBroker, InMemoryBroker, TaskiqEvents, TaskiqState
from taskiq_redis import ListQueueBroker

from app.core.config import settings
from app.services.storage import TaskStorage

_shared_fake_redis: Redis | None = None


def get_redis_client() -> Redis:
    global _shared_fake_redis
    if settings.in_memory_broker:
        if _shared_fake_redis is None:
            _shared_fake_redis = fakeredis.aioredis.FakeRedis(decode_responses=True)
        return _shared_fake_redis
    return Redis.from_url(settings.redis_url, decode_responses=True)


def create_broker() -> AsyncBroker:
    if settings.in_memory_broker:
        return InMemoryBroker()
    return ListQueueBroker(url=settings.redis_url)


broker = create_broker()


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def on_worker_startup(state: TaskiqState) -> None:
    redis = get_redis_client()
    state.redis = redis
    state.storage = TaskStorage(redis)


@broker.on_event(TaskiqEvents.WORKER_SHUTDOWN)
async def on_worker_shutdown(state: TaskiqState) -> None:
    if hasattr(state, "redis") and not settings.in_memory_broker:
        await state.redis.aclose()
