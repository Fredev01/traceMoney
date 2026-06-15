from typing import Protocol

from src.contexts.expenses.application.queries.find_expenses_by_week_query import (
    FindExpensesByWeekQuery,
)
from src.contexts.expenses.domain.expense.criteria import ExpenseCriteria
from src.contexts.expenses.public.read_models import ExpenseResponse


class ExpenseReadRepository(Protocol):
    async def find_by_criteria(self, criteria: ExpenseCriteria) -> list[ExpenseResponse]: ...


class FindExpensesByWeekHandler:
    def __init__(self, repository: ExpenseReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindExpensesByWeekQuery) -> list[ExpenseResponse]:
        criteria = ExpenseCriteria(
            date_from=query.week_start,
            date_to=query.week_end,
            order_by="expense_date",
            order="ASC",
            limit=500,
        )
        return await self._repository.find_by_criteria(criteria)
