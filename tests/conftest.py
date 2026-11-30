import os

# Устанавливаем переменную окружения ДО импорта модулей приложения,
# чтобы брокер Taskiq сразу инициализировался как InMemoryBroker.
os.environ["IN_MEMORY_BROKER"] = "true"
os.environ["TASK_SIMULATED_DELAY"] = "0.0"

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app, lifespan


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with (
        lifespan(app),
        AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://test",
        ) as ac,
    ):
        yield ac
