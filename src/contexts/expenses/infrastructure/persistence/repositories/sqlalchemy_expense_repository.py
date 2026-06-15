import uuid
from decimal import Decimal

from sqlalchemy import asc, delete, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.expenses.domain.category.value_objects import CategoryId
from src.contexts.expenses.domain.expense.criteria import ExpenseCriteria
from src.contexts.expenses.domain.expense.expense import Expense
from src.contexts.expenses.domain.expense.repository import ExpenseRepository
from src.contexts.expenses.domain.expense.value_objects import (
    ExpenseAmount,
    ExpenseId,
    ExpenseTag,
    PaymentMethod,
)
from src.contexts.expenses.infrastructure.persistence.models.expense_model import ExpenseModel


class SqlAlchemyExpenseRepository(ExpenseRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, expense: Expense) -> None:
        model = self._to_model(expense)
        existing = await self._session.get(ExpenseModel, str(expense.id.value))
        if existing:
            await self._session.merge(model)
        else:
            self._session.add(model)

    async def find_by_id(self, expense_id: ExpenseId) -> Expense | None:
        model = await self._session.get(ExpenseModel, str(expense_id.value))
        return self._to_entity(model) if model else None

    async def find_by_criteria(self, criteria: ExpenseCriteria) -> list[Expense]:
        stmt = select(ExpenseModel)
        if criteria.category_id:
            stmt = stmt.where(ExpenseModel.category_id == str(criteria.category_id))
        if criteria.tag:
            stmt = stmt.where(ExpenseModel.tag == criteria.tag)
        if criteria.payment_method:
            stmt = stmt.where(ExpenseModel.payment_method == criteria.payment_method)
        if criteria.date_from:
            stmt = stmt.where(ExpenseModel.expense_date >= criteria.date_from)
        if criteria.date_to:
            stmt = stmt.where(ExpenseModel.expense_date <= criteria.date_to)

        order_col = getattr(ExpenseModel, criteria.order_by, ExpenseModel.expense_date)
        stmt = stmt.order_by(desc(order_col) if criteria.order == "DESC" else asc(order_col))
        stmt = stmt.offset(criteria.offset).limit(criteria.limit)

        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, expense_id: ExpenseId) -> None:
        stmt = delete(ExpenseModel).where(ExpenseModel.id == str(expense_id.value))
        await self._session.execute(stmt)

    @staticmethod
    def _to_model(expense: Expense) -> ExpenseModel:
        return ExpenseModel(
            id=str(expense.id.value),
            amount=expense.amount.value,
            description=expense.description,
            category_id=str(expense.category_id.value),
            tag=expense.tag.value.value,
            payment_method=expense.payment_method.value.value,
            expense_date=expense.expense_date,
            created_at=expense.created_at,
            account_id=str(expense.account_id) if expense.account_id else None,
        )

    @staticmethod
    def _to_entity(model: ExpenseModel) -> Expense:
        return Expense(
            id=ExpenseId(uuid.UUID(model.id)),
            amount=ExpenseAmount(Decimal(str(model.amount))),
            description=model.description,
            category_id=CategoryId(uuid.UUID(model.category_id)),
            tag=ExpenseTag.from_string(model.tag),
            payment_method=PaymentMethod.from_string(model.payment_method),
            expense_date=model.expense_date,
            created_at=model.created_at,
            account_id=uuid.UUID(model.account_id) if model.account_id else None,
        )
