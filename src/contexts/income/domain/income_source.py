from dataclasses import dataclass
from enum import Enum

from src.contexts.shared.domain.value_object import ValueObject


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
