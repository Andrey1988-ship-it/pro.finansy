from redis.asyncio import Redis

from app.core.config import settings
from app.schemas.task import TaskResultResponse, TaskStatus, TaskSummaryResponse

TASK_KEY_PREFIX = "calc:task:"
TASKS_INDEX_KEY = "calc:tasks:index"


class TaskStorage:
    def __init__(self, redis: Redis) -> None:
        self._redis = redis

    async def create_task(self, task_id: str) -> None:
        record = TaskResultResponse(task_id=task_id, status=TaskStatus.PENDING)
        pipe = self._redis.pipeline()
        pipe.set(
            f"{TASK_KEY_PREFIX}{task_id}",
            record.model_dump_json(),
            ex=settings.task_ttl_seconds,
        )
        pipe.sadd(TASKS_INDEX_KEY, task_id)
        await pipe.execute()

    async def update_task(
        self,
        task_id: str,
        status: TaskStatus,
        result: float | None = None,
        error: str | None = None,
    ) -> None:
        record = TaskResultResponse(
            task_id=task_id,
            status=status,
            result=result,
            error=error,
        )
        await self._redis.set(
            f"{TASK_KEY_PREFIX}{task_id}",
            record.model_dump_json(),
            ex=settings.task_ttl_seconds,
        )

    async def get_task(self, task_id: str) -> TaskResultResponse | None:
        raw = await self._redis.get(f"{TASK_KEY_PREFIX}{task_id}")
        if raw is None:
            return None
        return TaskResultResponse.model_validate_json(raw)

    async def list_tasks(self) -> list[TaskSummaryResponse]:
        raw_ids = await self._redis.smembers(TASKS_INDEX_KEY)
        if not raw_ids:
            return []

        task_ids = sorted(str(tid) for tid in raw_ids)
        keys = [f"{TASK_KEY_PREFIX}{tid}" for tid in task_ids]
        raw_items = await self._redis.mget(keys)

        summaries: list[TaskSummaryResponse] = []
        for raw in raw_items:
            if raw is not None:
                parsed = TaskResultResponse.model_validate_json(raw)
                summaries.append(TaskSummaryResponse(task_id=parsed.task_id, status=parsed.status))
        return summaries
