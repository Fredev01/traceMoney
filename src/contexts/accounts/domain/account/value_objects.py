import uuid
from dataclasses import dataclass
from enum import StrEnum

from src.shared.domain.value_object import ValueObject


class AccountType(StrEnum):
    DEBITO = "DEBITO"
    CREDITO = "CREDITO"


@dataclass(frozen=True)
class AccountId(ValueObject):
    value: uuid.UUID

    @classmethod
    def generate(cls) -> "AccountId":
        return cls(value=uuid.uuid4())

    @classmethod
    def from_string(cls, value: str) -> "AccountId":
        return cls(value=uuid.UUID(value))

    def __str__(self) -> str:
        return str(self.value)
