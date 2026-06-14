from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.domain.value_object import ValueObject
from src.contexts.expenses.domain.exceptions.invalid_amount_exception import InvalidAmountException


@dataclass(frozen=True)
class ExpenseAmount(ValueObject):
    value: Decimal

    def __post_init__(self) -> None:
        if self.value <= Decimal("0"):
            raise InvalidAmountException(str(self.value))

    @classmethod
    def of(cls, value: float | str | Decimal) -> "ExpenseAmount":
        return cls(value=Decimal(str(value)))
