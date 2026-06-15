from calendar import monthrange
from datetime import date

from src.contexts.expenses.application.queries.find_expenses_by_month.find_expenses_by_month_query import (
    FindExpensesByMonthQuery,
)
from src.contexts.expenses.domain.expense_criteria import ExpenseCriteria
from src.contexts.expenses.domain.expense_repository import ExpenseRepository
from src.contexts.expenses.infrastructure.persistence.mappers.expense_mapper import ExpenseMapper
from src.contexts.expenses.public.read_queries.expense_response import ExpenseResponse


class FindExpensesByMonthHandler:
    def __init__(self, repository: ExpenseRepository) -> None:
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
        expenses = await self._repository.find_by_criteria(criteria)
        return [ExpenseMapper.to_response(e) for e in expenses]
