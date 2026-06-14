from dataclasses import dataclass
from enum import Enum

from src.contexts.shared.domain.value_object import ValueObject


class ExpenseTagEnum(str, Enum):
    FIJO = "FIJO"
    VARIABLE = "VARIABLE"
    HORMIGA = "HORMIGA"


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
