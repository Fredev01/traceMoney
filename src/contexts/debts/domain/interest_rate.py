from dataclasses import dataclass
from decimal import Decimal

from src.contexts.shared.domain.value_object import ValueObject
from src.contexts.shared.domain.domain_exception import DomainException


class InvalidInterestRateException(DomainException):
    def __init__(self, rate: str) -> None:
        super().__init__(f"Tasa de interés '{rate}' inválida. Debe ser >= 0.", "INVALID_INTEREST_RATE")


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
