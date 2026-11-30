import asyncio

import structlog
from taskiq import Context, TaskiqDepends

from app.core.config import settings
from app.core.logging import logger
from app.schemas.task import Operator, TaskStatus
from app.services.calculator import DivisionByZeroError, calculate
from app.services.storage import TaskStorage
from app.worker.broker import broker


@broker.task
async def execute_calculation_task(
    task_id: str,
    x: int,
    y: int,
    operator: Operator,
    context: Context = TaskiqDepends(),  # noqa: B008
) -> float | None:
    structlog.contextvars.bind_contextvars(task_id=task_id)
    storage: TaskStorage = context.state.storage

    logger.info("Starting background calculation", x=x, y=y, operator=operator.value)
    await storage.update_task(task_id=task_id, status=TaskStatus.RUNNING)

    if settings.task_simulated_delay > 0:
        await asyncio.sleep(settings.task_simulated_delay)

    try:
        res = calculate(x=x, y=y, operator=operator)
    except DivisionByZeroError as exc:
        logger.warning("Calculation failed due to division by zero")
        await storage.update_task(task_id=task_id, status=TaskStatus.FAILED, error=str(exc))
        return None
    except Exception as exc:
        logger.exception("Unexpected calculation error")
        await storage.update_task(task_id=task_id, status=TaskStatus.FAILED, error=str(exc))
        return None

    await storage.update_task(task_id=task_id, status=TaskStatus.SUCCESS, result=res)
    logger.info("Calculation completed successfully", result=res)
    return res
