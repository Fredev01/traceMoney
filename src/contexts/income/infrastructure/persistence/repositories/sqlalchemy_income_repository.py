import uuid
from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.income.domain.income.income import Income
from src.contexts.income.domain.income.repository import IncomeRepository
from src.contexts.income.domain.income.value_objects import IncomeAmount, IncomeId, IncomeSource
from src.contexts.income.infrastructure.persistence.models.income_model import IncomeModel


class SqlAlchemyIncomeRepository(IncomeRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, income: Income) -> None:
        model = self._to_model(income)
        existing = await self._session.get(IncomeModel, str(income.id.value))
        if existing:
            await self._session.merge(model)
        else:
            self._session.add(model)

    async def find_by_id(self, income_id: IncomeId) -> Income | None:
        model = await self._session.get(IncomeModel, str(income_id.value))
        return self._to_entity(model) if model else None

    async def find_by_month(self, year: int, month: int) -> list[Income]:
        last_day = monthrange(year, month)[1]
        stmt = (
            select(IncomeModel)
            .where(IncomeModel.income_date >= date(year, month, 1))
            .where(IncomeModel.income_date <= date(year, month, last_day))
            .order_by(IncomeModel.income_date.desc())
        )
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, income_id: IncomeId) -> None:
        stmt = delete(IncomeModel).where(IncomeModel.id == str(income_id.value))
        await self._session.execute(stmt)

    @staticmethod
    def _to_model(income: Income) -> IncomeModel:
        return IncomeModel(
            id=str(income.id.value),
            amount=income.amount.value,
            source=income.source.value,
            note=income.note,
            income_date=income.income_date,
            created_at=income.created_at,
            account_id=str(income.account_id) if income.account_id else None,
        )

    @staticmethod
    def _to_entity(model: IncomeModel) -> Income:
        return Income(
            id=IncomeId(uuid.UUID(model.id)),
            amount=IncomeAmount(Decimal(str(model.amount))),
            source=IncomeSource(model.source),
            note=model.note,
            income_date=model.income_date,
            created_at=model.created_at,
            account_id=uuid.UUID(model.account_id) if model.account_id else None,
        )
