import uuid
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.contexts.debts.domain.credit_card.credit_card import CreditCard
from src.contexts.debts.domain.credit_card.repository import CreditCardRepository
from src.contexts.debts.infrastructure.persistence.models.credit_card_model import CreditCardModel


class SqlAlchemyCreditCardRepository(CreditCardRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, card: CreditCard) -> None:
        model = self._to_model(card)
        existing = await self._session.get(CreditCardModel, str(card.id))
        if existing:
            await self._session.merge(model)
        else:
            self._session.add(model)

    async def find_by_id(self, card_id: uuid.UUID) -> CreditCard | None:
        model = await self._session.get(CreditCardModel, str(card_id))
        return self._to_entity(model) if model else None

    async def find_all(self) -> list[CreditCard]:
        result = await self._session.execute(select(CreditCardModel).order_by(CreditCardModel.bank_name))
        return [self._to_entity(m) for m in result.scalars().all()]

    async def delete(self, card_id: uuid.UUID) -> None:
        stmt = delete(CreditCardModel).where(CreditCardModel.id == str(card_id))
        await self._session.execute(stmt)

    @staticmethod
    def _to_model(card: CreditCard) -> CreditCardModel:
        return CreditCardModel(
            id=str(card.id),
            bank_name=card.bank_name,
            credit_limit=card.credit_limit,
            cut_day=card.cut_day,
            payment_due_day=card.payment_due_day,
            color=card.color,
            created_at=card.created_at,
        )

    @staticmethod
    def _to_entity(model: CreditCardModel) -> CreditCard:
        return CreditCard(
            id=uuid.UUID(model.id),
            bank_name=model.bank_name,
            credit_limit=Decimal(str(model.credit_limit)),
            cut_day=model.cut_day,
            payment_due_day=model.payment_due_day,
            color=model.color,
            created_at=model.created_at,
        )
