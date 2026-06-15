import uuid
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from src.contexts.debts.domain.installment_plan.errors import InvalidInterestRateException
from src.shared.domain.value_object import ValueObject


@dataclass(frozen=True)
class DebtId(ValueObject):
    value: uuid.UUID

    @classmethod
    def generate(cls) -> "DebtId":
        return cls(value=uuid.uuid4())

    @classmethod
    def from_string(cls, value: str) -> "DebtId":
        return cls(value=uuid.UUID(value))

    def __str__(self) -> str:
        return str(self.value)


@dataclass(frozen=True)
class InterestRate(ValueObject):
    value: Decimal

    def __post_init__(self) -> None:
        if self.value < Decimal("0"):
            raise InvalidInterestRateException(str(self.value))

    @classmethod
    def zero(cls) -> "InterestRate":
        return cls(value=Decimal("0"))

    @classmethod
    def of(cls, value: float | str | Decimal) -> "InterestRate":
        return cls(value=Decimal(str(value)))

    @property
    def is_msi(self) -> bool:
        return self.value == Decimal("0")


class PaymentStatusEnum(str, Enum):
    PENDIENTE = "PENDIENTE"
    PAGADO = "PAGADO"


@dataclass(frozen=True)
class PaymentStatus(ValueObject):
    value: PaymentStatusEnum

    @classmethod
    def pendiente(cls) -> "PaymentStatus":
        return cls(value=PaymentStatusEnum.PENDIENTE)

    @classmethod
    def pagado(cls) -> "PaymentStatus":
        return cls(value=PaymentStatusEnum.PAGADO)

    @property
    def is_paid(self) -> bool:
        return self.value == PaymentStatusEnum.PAGADO
