from src.contexts.income.application.queries.find_income_by_month.find_income_by_month_query import (
    FindIncomeByMonthQuery,
)
from src.contexts.income.domain.income_repository import IncomeRepository
from src.contexts.income.public.read_queries.income_response import IncomeResponse


class FindIncomeByMonthHandler:
    def __init__(self, repository: IncomeRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindIncomeByMonthQuery) -> list[IncomeResponse]:
        incomes = await self._repository.find_by_month(query.year, query.month)
        return [
            IncomeResponse(
                id=i.id.value,
                amount=i.amount.value,
                source=i.source.value,
                note=i.note,
                income_date=i.income_date,
                created_at=i.created_at,
            )
            for i in incomes
        ]
