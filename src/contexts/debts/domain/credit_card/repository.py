import uuid
from abc import ABC, abstractmethod

from src.contexts.debts.domain.credit_card.credit_card import CreditCard


class CreditCardRepository(ABC):
    @abstractmethod
    async def save(self, card: CreditCard) -> None: ...

    @abstractmethod
    async def find_by_id(self, card_id: uuid.UUID) -> CreditCard | None: ...

    @abstractmethod
    async def find_all(self) -> list[CreditCard]: ...

    @abstractmethod
    async def delete(self, card_id: uuid.UUID) -> None: ...
