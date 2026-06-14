from dataclasses import dataclass
from enum import Enum

from src.contexts.shared.domain.value_object import ValueObject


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
