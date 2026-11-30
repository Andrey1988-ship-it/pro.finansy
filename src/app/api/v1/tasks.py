from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.core.logging import logger
from app.schemas.task import (
    CalculationRequest,
    TaskCreatedResponse,
    TaskResultResponse,
    TaskSummaryResponse,
)
from app.services.storage import TaskStorage
from app.worker.tasks import execute_calculation_task

router = APIRouter(prefix="/tasks", tags=["Tasks"])


def get_storage(request: Request) -> TaskStorage:
    storage: TaskStorage = request.app.state.storage
    return storage


StorageDep = Annotated[TaskStorage, Depends(get_storage)]


@router.post(
    "",
    response_model=TaskCreatedResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Создать фоновую задачу вычисления",
)
async def create_calculation_task(
    payload: CalculationRequest,
    storage: StorageDep,
) -> TaskCreatedResponse:
    task_id = str(uuid4())
    await storage.create_task(task_id)
    await execute_calculation_task.kiq(
        task_id=task_id,
        x=payload.x,
        y=payload.y,
        operator=payload.operator,
    )
    logger.info("Dispatched calculation task", task_id=task_id)
    return TaskCreatedResponse(task_id=task_id)


@router.get(
    "/{task_id}",
    response_model=TaskResultResponse,
    summary="Получить результат выполнения задачи по ID",
)
async def get_task_result(
    task_id: str,
    storage: StorageDep,
) -> TaskResultResponse:
    task = await storage.get_task(task_id)
    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task '{task_id}' not found",
        )
    return task


@router.get(
    "",
    response_model=list[TaskSummaryResponse],
    summary="Получить список всех задач и их статусов",
)
async def list_all_tasks(
    storage: StorageDep,
) -> list[TaskSummaryResponse]:
    return await storage.list_tasks()
