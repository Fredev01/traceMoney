import uuid
from decimal import Decimal

from src.contexts.expenses.domain.category_id import CategoryId
from src.contexts.expenses.domain.expense import Expense
from src.contexts.expenses.domain.expense_amount import ExpenseAmount
from src.contexts.expenses.domain.expense_id import ExpenseId
from src.contexts.expenses.domain.expense_tag import ExpenseTag
from src.contexts.expenses.domain.payment_method import PaymentMethod
from src.contexts.expenses.infrastructure.persistence.models.expense_model import ExpenseModel
from src.contexts.expenses.public.read_queries.expense_response import ExpenseResponse


class ExpenseMapper:
    @staticmethod
    def to_model(expense: Expense) -> ExpenseModel:
        return ExpenseModel(
            id=str(expense.id.value),
            amount=expense.amount.value,
            description=expense.description,
            category_id=str(expense.category_id.value),
            tag=expense.tag.value.value,
            payment_method=expense.payment_method.value.value,
            expense_date=expense.expense_date,
            created_at=expense.created_at,
        )

    @staticmethod
    def to_entity(model: ExpenseModel) -> Expense:
        return Expense(
            id=ExpenseId(uuid.UUID(model.id)),
            amount=ExpenseAmount(Decimal(str(model.amount))),
            description=model.description,
            category_id=CategoryId(uuid.UUID(model.category_id)),
            tag=ExpenseTag.from_string(model.tag),
            payment_method=PaymentMethod.from_string(model.payment_method),
            expense_date=model.expense_date,
            created_at=model.created_at,
        )

    @staticmethod
    def to_response(expense: Expense, category_name: str | None = None) -> ExpenseResponse:
        return ExpenseResponse(
            id=expense.id.value,
            amount=expense.amount.value,
            description=expense.description,
            category_id=expense.category_id.value,
            category_name=category_name,
            tag=expense.tag.value.value,
            payment_method=expense.payment_method.value.value,
            expense_date=expense.expense_date,
            created_at=expense.created_at,
        )
