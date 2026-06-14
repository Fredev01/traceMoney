from dataclasses import dataclass


@dataclass(frozen=True)
class ValueObject:
    def equals(self, other: object) -> bool:
        return isinstance(other, self.__class__) and self.__dict__ == other.__dict__
