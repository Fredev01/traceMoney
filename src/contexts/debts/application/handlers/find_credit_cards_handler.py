from typing import Protocol

from src.contexts.debts.application.queries.find_credit_cards_query import FindCreditCardsQuery
from src.contexts.debts.public.read_models import CreditCardResponse


class CreditCardReadRepository(Protocol):
    async def find_all(self) -> list[CreditCardResponse]: ...


class FindCreditCardsHandler:
    def __init__(self, repository: CreditCardReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindCreditCardsQuery) -> list[CreditCardResponse]:
        return await self._repository.find_all()
