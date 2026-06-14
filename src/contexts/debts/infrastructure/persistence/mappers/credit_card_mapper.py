import uuid
from decimal import Decimal

from src.contexts.debts.domain.credit_card import CreditCard
from src.contexts.debts.infrastructure.persistence.models.credit_card_model import CreditCardModel


class CreditCardMapper:
    @staticmethod
    def to_model(card: CreditCard) -> CreditCardModel:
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
    def to_entity(model: CreditCardModel) -> CreditCard:
        return CreditCard(
            id=uuid.UUID(model.id),
            bank_name=model.bank_name,
            credit_limit=Decimal(str(model.credit_limit)),
            cut_day=model.cut_day,
            payment_due_day=model.payment_due_day,
            color=model.color,
            created_at=model.created_at,
        )
