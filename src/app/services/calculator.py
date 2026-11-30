from app.schemas.task import Operator


class DivisionByZeroError(Exception):
    """Raised when attempting to divide by zero."""


def calculate(x: int, y: int, operator: Operator) -> float:
    match operator:
        case Operator.ADD:
            return float(x + y)
        case Operator.SUB:
            return float(x - y)
        case Operator.MUL:
            return float(x * y)
        case Operator.DIV:
            if y == 0:
                raise DivisionByZeroError("Division by zero")
            return x / y
