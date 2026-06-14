import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.infrastructure.persistence.models.credit_card_model import CreditCardModel
from src.contexts.debts.public.read_models import CreditCardResponse


class CreditCardReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self) -> list[CreditCardResponse]:
        result = await self._session.execute(select(CreditCardModel).order_by(CreditCardModel.bank_name))
        return [self._to_response(m) for m in result.scalars().all()]

    @staticmethod
    def _to_response(model: CreditCardModel) -> CreditCardResponse:
        return CreditCardResponse(
            id=uuid.UUID(model.id),
            bank_name=model.bank_name,
            credit_limit=Decimal(str(model.credit_limit)),
            cut_day=model.cut_day,
            payment_due_day=model.payment_due_day,
            color=model.color,
            created_at=model.created_at,
        )
