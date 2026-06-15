import uuid
from decimal import Decimal

from sqlalchemy import asc, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.expenses.domain.expense.criteria import ExpenseCriteria
from src.contexts.expenses.infrastructure.persistence.models.expense_model import ExpenseModel
from src.contexts.expenses.public.read_models import ExpenseResponse


class ExpenseReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_criteria(self, criteria: ExpenseCriteria) -> list[ExpenseResponse]:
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
        return [self._to_response(m) for m in result.scalars().all()]

    @staticmethod
    def _to_response(model: ExpenseModel) -> ExpenseResponse:
        return ExpenseResponse(
            id=uuid.UUID(model.id),
            amount=Decimal(str(model.amount)),
            description=model.description,
            category_id=uuid.UUID(model.category_id),
            category_name=None,
            tag=model.tag,
            payment_method=model.payment_method,
            expense_date=model.expense_date,
            created_at=model.created_at,
            account_id=uuid.UUID(model.account_id) if model.account_id else None,
        )
