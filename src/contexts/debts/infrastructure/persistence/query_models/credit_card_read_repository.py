import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.accounts.infrastructure.persistence.models.account_model import AccountModel
from src.contexts.debts.public.read_models import CreditCardResponse


class CreditCardReadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def find_all(self) -> list[CreditCardResponse]:
        result = await self._session.execute(
            select(AccountModel)
            .where(AccountModel.account_type == "CREDITO")
            .order_by(AccountModel.bank_name)
        )
        return [self._to_response(m) for m in result.scalars().all()]

    @staticmethod
    def _to_response(model: AccountModel) -> CreditCardResponse:
        return CreditCardResponse(
            id=uuid.UUID(model.id),
            bank_name=model.bank_name,
            credit_limit=Decimal(str(model.credit_limit)) if model.credit_limit else Decimal("0"),
            cut_day=model.cut_day or 1,
            payment_due_day=model.payment_due_day or 1,
            color=model.color,
            created_at=model.created_at,
        )
