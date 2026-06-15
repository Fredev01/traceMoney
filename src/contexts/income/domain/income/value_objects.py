import uuid
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from src.contexts.income.domain.income.errors import InvalidIncomeAmountException
from src.shared.domain.value_object import ValueObject


@dataclass(frozen=True)
class IncomeId(ValueObject):
    value: uuid.UUID

    @classmethod
    def generate(cls) -> "IncomeId":
        return cls(value=uuid.uuid4())

    @classmethod
    def from_string(cls, value: str) -> "IncomeId":
        return cls(value=uuid.UUID(value))

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class IncomeAmount(ValueObject):
    value: Decimal

    def __post_init__(self) -> None:
        if self.value <= Decimal("0"):
            raise InvalidIncomeAmountException(str(self.value))

    @classmethod
    def of(cls, value: float | str | Decimal) -> "IncomeAmount":
        return cls(value=Decimal(str(value)))


class IncomeSourceEnum(str, Enum):
    SUELDO = "SUELDO"
    FREELANCE = "FREELANCE"
    BONO = "BONO"
    INVERSION = "INVERSION"
    RENTA = "RENTA"
    OTRO = "OTRO"


@dataclass(frozen=True)
class IncomeSource(ValueObject):
    value: str

    @classmethod
    def from_string(cls, value: str) -> "IncomeSource":
        return cls(value=value.upper())
