from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.domain.value_object import ValueObject
from src.contexts.shared.domain.domain_exception import DomainException


class InvalidIncomeAmountException(DomainException):
    def __init__(self, amount: str) -> None:
        super().__init__(f"El monto de ingreso '{amount}' debe ser mayor a cero.", "INVALID_INCOME_AMOUNT")


@dataclass(frozen=True)
class IncomeAmount(ValueObject):
    value: Decimal

    def __post_init__(self) -> None:
        if self.value <= Decimal("0"):
            raise InvalidIncomeAmountException(str(self.value))

    @classmethod
    def of(cls, value: float | str | Decimal) -> "IncomeAmount":
        return cls(value=Decimal(str(value)))
