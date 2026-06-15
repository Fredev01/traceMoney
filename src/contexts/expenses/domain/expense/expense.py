import uuid
from dataclasses import dataclass
from datetime import date, datetime

from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.expense.value_objects import (
    ExpenseAmount,
    ExpenseId,
    ExpenseTag,
    PaymentMethod,
)
from src.shared.domain.aggregate_root import AggregateRoot


@dataclass
class Expense(AggregateRoot):
    id: ExpenseId
    amount: ExpenseAmount
    description: str
    category_id: CategoryId
    tag: ExpenseTag
    payment_method: PaymentMethod
    expense_date: date
    created_at: datetime
    account_id: uuid.UUID | None = None

    @classmethod
    def create(
        cls,
        id: ExpenseId,
        amount: ExpenseAmount,
        description: str,
        category_id: CategoryId,
        tag: ExpenseTag,
        payment_method: PaymentMethod,
        expense_date: date,
        account_id: uuid.UUID | None = None,
    ) -> "Expense":
        from src.contexts.expenses.domain.expense.events import ExpenseCreatedEvent

        now = datetime.utcnow()
        expense = cls(
            id=id,
            amount=amount,
            description=description,
            category_id=category_id,
            tag=tag,
            payment_method=payment_method,
            expense_date=expense_date,
            created_at=now,
            account_id=account_id,
        )
        expense.record(
            ExpenseCreatedEvent(
                aggregate_id=id.value,
                amount=amount.value,
                description=description,
                tag=tag.value.value,
            )
        )
        return expense

    def update(
        self,
        amount: ExpenseAmount | None = None,
        description: str | None = None,
        category_id: CategoryId | None = None,
        tag: ExpenseTag | None = None,
        payment_method: PaymentMethod | None = None,
        expense_date: date | None = None,
        account_id: uuid.UUID | None = None,
    ) -> None:
        if amount is not None:
            self.amount = amount
        if description is not None:
            self.description = description
        if category_id is not None:
            self.category_id = category_id
        if tag is not None:
            self.tag = tag
        if payment_method is not None:
            self.payment_method = payment_method
        if expense_date is not None:
            self.expense_date = expense_date
        self.account_id = account_id
