from httpx import AsyncClient


async def test_full_task_lifecycle(client: AsyncClient) -> None:
    # 1. Создание задачи
    create_resp = await client.post(
        "/api/v1/tasks",
        json={"x": 20, "y": 4, "operator": "/"},
    )
    assert create_resp.status_code == 202
    task_id = create_resp.json()["task_id"]
    assert isinstance(task_id, str)

    # 2. Получение результата (в InMemoryBroker выполняется синхронно при kiq)
    result_resp = await client.get(f"/api/v1/tasks/{task_id}")
    assert result_resp.status_code == 200
    data = result_resp.json()
    assert data == {
        "task_id": task_id,
        "status": "SUCCESS",
        "result": 5.0,
        "error": None,
    }

    # 3. Список всех задач
    list_resp = await client.get("/api/v1/tasks")
    assert list_resp.status_code == 200
    tasks = list_resp.json()
    assert any(t["task_id"] == task_id and t["status"] == "SUCCESS" for t in tasks)


async def test_validation_zero_division(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/tasks",
        json={"x": 10, "y": 0, "operator": "/"},
    )
    assert resp.status_code == 422


async def test_validation_invalid_operator(client: AsyncClient) -> None:
    resp = await client.post(
        "/api/v1/tasks",
        json={"x": 10, "y": 2, "operator": "^"},
    )
    assert resp.status_code == 422


async def test_get_nonexistent_task(client: AsyncClient) -> None:
    resp = await client.get("/api/v1/tasks/00000000-0000-0000-0000-000000000000")
    assert resp.status_code == 404


async def test_metrics_endpoint_available(client: AsyncClient) -> None:
    resp = await client.get("/metrics")
    assert resp.status_code == 200
    assert "http_requests_total" in resp.text
