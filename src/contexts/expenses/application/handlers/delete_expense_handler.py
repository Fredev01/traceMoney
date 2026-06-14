from src.contexts.expenses.application.commands.delete_expense_command import DeleteExpenseCommand
from src.contexts.expenses.domain.expense.value_objects import ExpenseId
from src.contexts.expenses.domain.expense.repository import ExpenseRepository
from src.contexts.expenses.domain.expense.errors import ExpenseNotFoundException


class DeleteExpenseHandler:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    async def handle(self, command: DeleteExpenseCommand) -> None:
        expense_id = ExpenseId.from_string(command.expense_id)
        expense = await self._repository.find_by_id(expense_id)
        if expense is None:
            raise ExpenseNotFoundException(command.expense_id)
        await self._repository.delete(expense_id)
