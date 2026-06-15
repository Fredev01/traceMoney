import uuid
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.accounts.infrastructure.persistence.models.account_model import AccountModel
from src.contexts.debts.domain.credit_card.credit_card import CreditCard
from src.contexts.debts.domain.credit_card.repository import CreditCardRepository


class SqlAlchemyCreditCardRepository(CreditCardRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, card: CreditCard) -> None:
        existing = await self._session.get(AccountModel, str(card.id))
        model = self._to_model(card)
        if existing:
            await self._session.merge(model)
        else:
            self._session.add(model)

    async def find_by_id(self, card_id: uuid.UUID) -> CreditCard | None:
        model = await self._session.get(AccountModel, str(card_id))
        if model is None or model.account_type != "CREDITO":
            return None
        return self._to_entity(model)

    async def find_all(self) -> list[CreditCard]:
        result = await self._session.execute(
            select(AccountModel)
            .where(AccountModel.account_type == "CREDITO")
            .order_by(AccountModel.bank_name)
        )
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, card_id: uuid.UUID) -> None:
        model = await self._session.get(AccountModel, str(card_id))
        if model:
            await self._session.delete(model)

    @staticmethod
    def _to_model(card: CreditCard) -> AccountModel:
        return AccountModel(
            id=str(card.id),
            account_type="CREDITO",
            bank_name=card.bank_name,
            color=card.color,
            credit_limit=card.credit_limit,
            cut_day=card.cut_day,
            payment_due_day=card.payment_due_day,
            created_at=card.created_at,
        )

    @staticmethod
    def _to_entity(model: AccountModel) -> CreditCard:
        return CreditCard(
            id=uuid.UUID(model.id),
            bank_name=model.bank_name,
            credit_limit=Decimal(str(model.credit_limit)) if model.credit_limit else Decimal("0"),
            cut_day=model.cut_day or 1,
            payment_due_day=model.payment_due_day or 1,
            color=model.color,
            created_at=model.created_at,
        )
