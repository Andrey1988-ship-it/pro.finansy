from enum import StrEnum
from typing import Self

from pydantic import BaseModel, Field, model_validator


class Operator(StrEnum):
    ADD = "+"
    SUB = "-"
    MUL = "*"
    DIV = "/"


class TaskStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


class CalculationRequest(BaseModel):
    x: int = Field(..., description="Первый операнд", examples=[10])
    y: int = Field(..., description="Второй операнд", examples=[5])
    operator: Operator = Field(..., description="Математический оператор", examples=["+"])

    @model_validator(mode="after")
    def check_zero_division(self) -> Self:
        if self.operator == Operator.DIV and self.y == 0:
            raise ValueError("Division by zero is not allowed")
        return self


class TaskCreatedResponse(BaseModel):
    task_id: str = Field(..., description="Уникальный идентификатор фоновой задачи")


class TaskResultResponse(BaseModel):
    task_id: str
    status: TaskStatus
    result: float | None = None
    error: str | None = None


class TaskSummaryResponse(BaseModel):
    task_id: str
    status: TaskStatus
