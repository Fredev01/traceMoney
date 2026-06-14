from dataclasses import dataclass
from enum import Enum

from src.contexts.shared.domain.value_object import ValueObject


class PaymentMethodEnum(str, Enum):
    EFECTIVO = "EFECTIVO"
    DEBITO = "DEBITO"
    CREDITO = "CREDITO"
    TRANSFERENCIA = "TRANSFERENCIA"


@dataclass(frozen=True)
class PaymentMethod(ValueObject):
    value: PaymentMethodEnum

    @classmethod
    def from_string(cls, value: str) -> "PaymentMethod":
        return cls(value=PaymentMethodEnum(value.upper()))
