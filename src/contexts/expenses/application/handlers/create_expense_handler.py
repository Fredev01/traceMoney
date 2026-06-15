import uuid

from src.contexts.expenses.application.commands.create_expense_command import CreateExpenseCommand
from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.expense.expense import Expense
from src.contexts.expenses.domain.expense.repository import ExpenseRepository
from src.contexts.expenses.domain.expense.value_objects import (
    ExpenseAmount,
    ExpenseId,
    ExpenseTag,
    PaymentMethod,
)
from src.shared.messaging.outbox_writer import OutboxWriter


class CreateExpenseHandler:
    def __init__(self, repository: ExpenseRepository, outbox: OutboxWriter) -> None:
        self._repository = repository
        self._outbox = outbox

    async def handle(self, command: CreateExpenseCommand) -> str:
        account_id = uuid.UUID(command.account_id) if command.account_id else None
        expense = Expense.create(
            id=ExpenseId.generate(),
            amount=ExpenseAmount.of(command.amount),
            description=command.description,
            category_id=CategoryId.from_string(command.category_id),
            tag=ExpenseTag.from_string(command.tag),
            payment_method=PaymentMethod.from_string(command.payment_method),
            expense_date=command.expense_date,
            account_id=account_id,
        )
        await self._repository.save(expense)
        self._outbox.add_all(expense.pull_domain_events())
        return str(expense.id)
