from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from uuid import uuid4

import structlog
from fastapi import FastAPI, Request, Response

from app.api.v1.tasks import router as tasks_router
from app.core.config import settings
from app.core.logging import logger, setup_logging
from app.core.telemetry import setup_telemetry
from app.services.storage import TaskStorage
from app.worker.broker import broker, get_redis_client


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    setup_logging()
    redis = get_redis_client()
    app.state.redis = redis
    app.state.storage = TaskStorage(redis)

    await broker.startup()
    logger.info("Application started", in_memory_broker=settings.in_memory_broker)
    yield
    await broker.shutdown()
    if not settings.in_memory_broker:
        await redis.aclose()
    logger.info("Application stopped")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

setup_telemetry(app)


@app.middleware("http")
async def request_context_middleware(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    structlog.contextvars.clear_contextvars()
    request_id = request.headers.get("X-Request-ID", str(uuid4()))
    structlog.contextvars.bind_contextvars(request_id=request_id)

    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


app.include_router(tasks_router, prefix="/api/v1")
