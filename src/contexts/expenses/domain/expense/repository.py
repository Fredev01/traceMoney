from abc import ABC, abstractmethod

from src.contexts.expenses.domain.expense.criteria import ExpenseCriteria
from src.contexts.expenses.domain.expense.expense import Expense
from src.contexts.expenses.domain.expense.value_objects import ExpenseId


class ExpenseRepository(ABC):
    @abstractmethod
    async def save(self, expense: Expense) -> None: ...

    @abstractmethod
    async def find_by_id(self, expense_id: ExpenseId) -> Expense | None: ...

    @abstractmethod
    async def find_by_criteria(self, criteria: ExpenseCriteria) -> list[Expense]: ...

    @abstractmethod
    async def delete(self, expense_id: ExpenseId) -> None: ...
