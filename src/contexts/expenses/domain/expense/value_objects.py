import uuid
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from src.contexts.expenses.domain.expense.errors import InvalidAmountException
from src.shared.domain.value_object import ValueObject


class ExpenseTagEnum(str, Enum):
    FIJO = "FIJO"
    VARIABLE = "VARIABLE"
    HORMIGA = "HORMIGA"


class PaymentMethodEnum(str, Enum):
    EFECTIVO = "EFECTIVO"
    DEBITO = "DEBITO"
    CREDITO = "CREDITO"
    TRANSFERENCIA = "TRANSFERENCIA"


@dataclass(frozen=True)
class ExpenseId(ValueObject):
    value: uuid.UUID

    @classmethod
    def generate(cls) -> "ExpenseId":
        return cls(value=uuid.uuid4())

    @classmethod
    def from_string(cls, value: str) -> "ExpenseId":
        return cls(value=uuid.UUID(value))

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class ExpenseAmount(ValueObject):
    value: Decimal

    def __post_init__(self) -> None:
        if self.value <= Decimal("0"):
            raise InvalidAmountException(str(self.value))

    @classmethod
    def of(cls, value: float | str | Decimal) -> "ExpenseAmount":
        return cls(value=Decimal(str(value)))


@dataclass(frozen=True)
class ExpenseTag(ValueObject):
    value: ExpenseTagEnum

    @classmethod
    def fijo(cls) -> "ExpenseTag":
        return cls(value=ExpenseTagEnum.FIJO)

    @classmethod
    def variable(cls) -> "ExpenseTag":
        return cls(value=ExpenseTagEnum.VARIABLE)

    @classmethod
    def hormiga(cls) -> "ExpenseTag":
        return cls(value=ExpenseTagEnum.HORMIGA)

    @classmethod
    def from_string(cls, value: str) -> "ExpenseTag":
        return cls(value=ExpenseTagEnum(value.upper()))


@dataclass(frozen=True)
class PaymentMethod(ValueObject):
    value: PaymentMethodEnum

    @classmethod
    def from_string(cls, value: str) -> "PaymentMethod":
        return cls(value=PaymentMethodEnum(value.upper()))


