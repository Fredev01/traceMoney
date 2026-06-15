from typing import Protocol

from src.contexts.income.application.queries.find_income_by_month_query import (
    FindIncomeByMonthQuery,
)
from src.contexts.income.public.read_models import IncomeResponse


class IncomeReadRepository(Protocol):
    async def find_by_month(self, year: int, month: int) -> list[IncomeResponse]: ...


class FindIncomeByMonthHandler:
    def __init__(self, repository: IncomeReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindIncomeByMonthQuery) -> list[IncomeResponse]:
        return await self._repository.find_by_month(query.year, query.month)
