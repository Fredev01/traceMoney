import uuid

from src.contexts.expenses.application.commands.update_expense_command import UpdateExpenseCommand
from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.expense.errors import ExpenseNotFoundException
from src.contexts.expenses.domain.expense.repository import ExpenseRepository
from src.contexts.expenses.domain.expense.value_objects import (
    ExpenseAmount,
    ExpenseId,
    ExpenseTag,
    PaymentMethod,
)


class UpdateExpenseHandler:
    def __init__(self, repository: ExpenseRepository) -> None:
        self._repository = repository

    async def handle(self, command: UpdateExpenseCommand) -> None:
        expense_id = ExpenseId.from_string(command.expense_id)
        expense = await self._repository.find_by_id(expense_id)
        if expense is None:
            raise ExpenseNotFoundException(command.expense_id)

        account_id = uuid.UUID(command.account_id) if command.account_id else None
        expense.update(
            amount=ExpenseAmount.of(command.amount) if command.amount is not None else None,
            description=command.description,
            category_id=CategoryId.from_string(command.category_id) if command.category_id else None,
            tag=ExpenseTag.from_string(command.tag) if command.tag else None,
            payment_method=PaymentMethod.from_string(command.payment_method) if command.payment_method else None,
            expense_date=command.expense_date,
            account_id=account_id,
        )
        await self._repository.save(expense)
