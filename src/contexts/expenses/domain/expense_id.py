import uuid
from dataclasses import dataclass

from src.contexts.shared.domain.value_object import ValueObject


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
