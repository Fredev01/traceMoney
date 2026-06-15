from src.contexts.expenses.application.commands.create_expense.create_expense_command import (
    CreateExpenseCommand,
)
from src.contexts.expenses.domain.category_id import CategoryId
from src.contexts.expenses.domain.expense import Expense
from src.contexts.expenses.domain.expense_amount import ExpenseAmount
from src.contexts.expenses.domain.expense_id import ExpenseId
from src.contexts.expenses.domain.expense_repository import ExpenseRepository
from src.contexts.expenses.domain.expense_tag import ExpenseTag
from src.contexts.expenses.domain.payment_method import PaymentMethod
from src.contexts.shared.infrastructure.event_bus import InMemoryEventBus
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class CreateExpenseHandler:
    def __init__(
        self,
        repository: ExpenseRepository,
        uow: SqlAlchemyUnitOfWork,
        event_bus: InMemoryEventBus,
    ) -> None:
        self._repository = repository
        self._uow = uow
        self._event_bus = event_bus

    async def handle(self, command: CreateExpenseCommand) -> str:
        expense = Expense.create(
            id=ExpenseId.generate(),
            amount=ExpenseAmount.of(command.amount),
            description=command.description,
            category_id=CategoryId.from_string(command.category_id),
            tag=ExpenseTag.from_string(command.tag),
            payment_method=PaymentMethod.from_string(command.payment_method),
            expense_date=command.expense_date,
        )
        async with self._uow:
            await self._repository.save(expense)
        await self._event_bus.publish_all(expense.pull_domain_events())
        return str(expense.id)
