from src.contexts.expenses.application.commands.update_expense.update_expense_command import (
    UpdateExpenseCommand,
)
from src.contexts.expenses.domain.category_id import CategoryId
from src.contexts.expenses.domain.exceptions.expense_not_found_exception import (
    ExpenseNotFoundException,
)
from src.contexts.expenses.domain.expense_amount import ExpenseAmount
from src.contexts.expenses.domain.expense_id import ExpenseId
from src.contexts.expenses.domain.expense_repository import ExpenseRepository
from src.contexts.expenses.domain.expense_tag import ExpenseTag
from src.contexts.expenses.domain.payment_method import PaymentMethod
from src.contexts.shared.infrastructure.unit_of_work import SqlAlchemyUnitOfWork


class UpdateExpenseHandler:
    def __init__(self, repository: ExpenseRepository, uow: SqlAlchemyUnitOfWork) -> None:
        self._repository = repository
        self._uow = uow

    async def handle(self, command: UpdateExpenseCommand) -> None:
        expense_id = ExpenseId.from_string(command.expense_id)
        expense = await self._repository.find_by_id(expense_id)
        if expense is None:
            raise ExpenseNotFoundException(command.expense_id)

        expense.update(
            amount=ExpenseAmount.of(command.amount) if command.amount is not None else None,
            description=command.description,
            category_id=CategoryId.from_string(command.category_id) if command.category_id else None,
            tag=ExpenseTag.from_string(command.tag) if command.tag else None,
            payment_method=PaymentMethod.from_string(command.payment_method) if command.payment_method else None,
            expense_date=command.expense_date,
        )
        async with self._uow:
            await self._repository.save(expense)
