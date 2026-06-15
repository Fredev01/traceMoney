import uuid
from calendar import monthrange
from datetime import date
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.income.infrastructure.persistence.models.income_model import IncomeModel
from src.contexts.income.public.read_models import IncomeResponse


class IncomeReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_by_month(self, year: int, month: int) -> list[IncomeResponse]:
        last_day = monthrange(year, month)[1]
        stmt = (
            select(IncomeModel)
            .where(IncomeModel.income_date >= date(year, month, 1))
            .where(IncomeModel.income_date <= date(year, month, last_day))
            .order_by(IncomeModel.income_date.desc())
        )
        result = await self._session.execute(stmt)
        return [self._to_response(m) for m in result.scalars().all()]

    @staticmethod
    def _to_response(model: IncomeModel) -> IncomeResponse:
        return IncomeResponse(
            id=uuid.UUID(model.id),
            amount=Decimal(str(model.amount)),
            source=model.source,
            note=model.note,
            income_date=model.income_date,
            created_at=model.created_at,
            account_id=uuid.UUID(model.account_id) if model.account_id else None,
        )
