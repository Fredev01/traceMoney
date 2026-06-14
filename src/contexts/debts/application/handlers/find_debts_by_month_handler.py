from typing import Protocol

from src.contexts.debts.application.queries.find_debts_by_month_query import FindDebtsByMonthQuery
from src.contexts.debts.public.read_models import MonthDebtSummaryResponse


class DebtReadRepository(Protocol):
    async def find_by_month(self, year: int, month: int) -> MonthDebtSummaryResponse: ...


class FindDebtsByMonthHandler:
    def __init__(self, repository: DebtReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindDebtsByMonthQuery) -> MonthDebtSummaryResponse:
        return await self._repository.find_by_month(query.year, query.month)
