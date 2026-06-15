from calendar import monthrange
from datetime import date
from typing import Protocol

from src.contexts.expenses.application.queries.find_expenses_by_month_query import (
    FindExpensesByMonthQuery,
)
from src.contexts.expenses.domain.expense.criteria import ExpenseCriteria
from src.contexts.expenses.public.read_models import ExpenseResponse


class ExpenseReadRepository(Protocol):
    async def find_by_criteria(self, criteria: ExpenseCriteria) -> list[ExpenseResponse]: ...


class FindExpensesByMonthHandler:
    def __init__(self, repository: ExpenseReadRepository) -> None:
        self._repository = repository

    async def handle(self, query: FindExpensesByMonthQuery) -> list[ExpenseResponse]:
        last_day = monthrange(query.year, query.month)[1]
        criteria = ExpenseCriteria(
            date_from=date(query.year, query.month, 1),
            date_to=date(query.year, query.month, last_day),
            category_id=query.category_id,
            tag=query.tag,
            payment_method=query.payment_method,
            order_by="expense_date",
            order="ASC",
            limit=1000,
        )
        return await self._repository.find_by_criteria(criteria)
