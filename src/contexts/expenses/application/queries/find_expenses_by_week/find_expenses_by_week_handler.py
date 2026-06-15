from src.contexts.expenses.application.queries.find_expenses_by_week.find_expenses_by_week_query import (
    FindExpensesByWeekQuery,
)
from src.contexts.expenses.domain.expense_criteria import ExpenseCriteria
from src.contexts.expenses.domain.expense_repository import ExpenseRepository
from src.contexts.expenses.infrastructure.persistence.mappers.expense_mapper import ExpenseMapper
from src.contexts.expenses.public.read_queries.expense_response import ExpenseResponse


class FindExpensesByWeekHandler:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindExpensesByWeekQuery) -> list[ExpenseResponse]:
        criteria = ExpenseCriteria(
            date_from=query.week_start,
            date_to=query.week_end,
            order_by="expense_date",
            order="ASC",
            limit=500,
        )
        expenses = await self._repository.find_by_criteria(criteria)
        return [ExpenseMapper.to_response(e) for e in expenses]
