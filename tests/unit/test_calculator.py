import pytest

from app.schemas.task import Operator
from app.services.calculator import DivisionByZeroError, calculate


@pytest.mark.parametrize(
    ("x", "y", "operator", "expected"),
    [
        (10, 5, Operator.ADD, 15.0),
        (-3, 7, Operator.ADD, 4.0),
        (10, 5, Operator.SUB, 5.0),
        (5, 10, Operator.SUB, -5.0),
        (4, 3, Operator.MUL, 12.0),
        (10, 4, Operator.DIV, 2.5),
    ],
)
def test_calculate_operations(x: int, y: int, operator: Operator, expected: float) -> None:
    assert calculate(x, y, operator) == expected


def test_calculate_division_by_zero() -> None:
    with pytest.raises(DivisionByZeroError, match="Division by zero"):
        calculate(10, 0, Operator.DIV)
