from src.contexts.expenses.application.commands.delete_expense.delete_expense_command import (
    DeleteExpenseCommand,
)
from src.contexts.expenses.domain.exceptions.expense_not_found_exception import (
    ExpenseNotFoundException,
)
from src.contexts.expenses.domain.expense_id import ExpenseId
from src.contexts.expenses.domain.expense_repository import ExpenseRepository
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class DeleteExpenseHandler:
    def __init__(self, repository: ExpenseRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: DeleteExpenseCommand) -> None:
        expense_id = ExpenseId.from_string(command.expense_id)
        expense = await self._repository.find_by_id(expense_id)
        if expense is None:
            raise ExpenseNotFoundException(command.expense_id)
        async with self._uow:
            await self._repository.delete(expense_id)
