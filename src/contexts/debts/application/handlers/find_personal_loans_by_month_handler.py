from typing import Protocol

from src.contexts.debts.application.queries.find_personal_loans_by_month_query import (
    FindPersonalLoansByMonthQuery,
)
from src.contexts.debts.public.read_models import MonthLoanSummaryResponse


class PersonalLoanReadRepositoryProtocol(Protocol):
    async def find_by_month(self, year: int, month: int) -> MonthLoanSummaryResponse: ...


class FindPersonalLoansByMonthHandler:
    def __init__(self, repository: PersonalLoanReadRepositoryProtocol) -> None:
        self._repository = repository

    async def handle(self, query: FindPersonalLoansByMonthQuery) -> MonthLoanSummaryResponse:
        return await self._repository.find_by_month(query.year, query.month)
